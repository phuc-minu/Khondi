# T0033 · Anywhere in under five seconds · Spec v2 (ADR-0002 amendment 1)

| Field | Value |
| --- | --- |
| Task | T0033-fast-options |
| Step | 7 · Spec v2 (Gate 1 proposal) |
| Author | Claude (architect) |
| For | Phil (approval), then Codex (implementation) |
| Date (UTC) | 2026-12-24 15:21 |
| Spec version | v2 (amends [v1](01-spec.md); amends [ADR-0002](../../architecture/ADR-0002-signed-in-ai-budgeting.md) §3, §5, §6, §7 and §8) |
| Based on | `main` at `10ad283`, including the contract from [#129](https://github.com/phuc-minu/Khondi/pull/129) |
| Related | epic #94; [#125](https://github.com/phuc-minu/Khondi/pull/125), #129, [#130](https://github.com/phuc-minu/Khondi/issues/130), [#131](https://github.com/phuc-minu/Khondi/issues/131); [architecture and QA review](https://github.com/phuc-minu/Khondi/blob/7b82d1a7ec483b5df744b4d890039d8b8f6e0189/docs/tasks/T0033-fast-options/05-claude-review-r1.md) |

## Goal
A signed-in traveller who leaves the destination blank sees five priced places in under five seconds, then reads a breakdown only for the places they open. Spend stays counted and capped, and Khondi still stores no trip or result.

## What v2 changes from v1
v1 acceptance criteria 1–4 stand, except as stated here.

| # | v1 said | v2 decides |
| --- | --- | --- |
| D1 | Accounting is part of the backend slice | The [#131](https://github.com/phuc-minu/Khondi/issues/131) timeout fix, with regression tests, merges first, on its own |
| D2 | "Short-lived authenticated state" | A signed report held in browser memory for 30 minutes, under a new dedicated signing key |
| D3 | No storage decision | PostgreSQL holds detail claims and concurrency leases only. No trip, price or result is stored |
| D4 | "Coalesce concurrent opens" server-side | The browser joins its own duplicate opens. The server refuses a second claim with no provider call, because it has no stored result to share |
| D5 | Five successful distinct details per report | Also a hard ceiling of 12 provider attempts per report |

## 1. First: timeout accounting (#131)
On `main`, `service.generate` assumes the worst case before the call only for `anthropic`. An OpenAI call cut off by the 20 s deadline settles at $0.

**Rule, for every paid adapter and both the named and blank paths:** an attempt costs its reported usage. If usage was not reported (timeout, cancellation, disconnect, error, crash, missing usage), it costs the worst case, `input ceiling × input price + output ceiling × output price`.

- Set the SDK `max_retries=0`. The service makes the retries, so it knows how many attempts were started. It keeps the current limit of two attempts, retries 429, 5xx, connection errors and invalid output once, and never retries after a timeout.
- Before each call, the settled figure is known spend plus one worst case. Replace that worst case with reported usage when the provider returns. A charged first attempt followed by a timed-out second one therefore settles at `reported + one worst case`, not at zero, the first cost alone or two worst cases.
- Settlement must complete when the request is cancelled (shield it).
- A reservation older than 10 minutes moves to **spent**. Today `reserve` releases it for free. This replaces ADR-0002 §6's stale release.
- A request refused before a provider call (401, 422, 429, cap reached, input over its ceiling) adds no spend.

**Regression tests**, written first and shown failing on `main` where the defect exists: for both `openai` and `anthropic`, timeout, task cancellation and client disconnect, each on the first attempt and after a charged failed attempt; reported usage counted once; a later request refused by the cap because of the retained spend; denied requests free; stale reservation charged. Provider fakes only. No live call.

This does not correct months already under-counted. The vendor billing console limit remains the second guard.

## 2. Signed report in browser memory
- **Routes.** `POST /v1/anywhere-reports` (trip → #129's `AnywhereReport` plus `report_token` and `expires_at`) and `POST /v1/anywhere-details` (`report_token`, `option_index` → one `BudgetOption`). Next.js proxies them at `/api/budget/anywhere` and `/api/budget/anywhere/detail` with the same session, JSON content-type and `no-store` checks as `/api/budget`. Both paths are added to the Clerk middleware matcher.
- **Token.** `base64url(payload).base64url(mac)`, at most 16 KiB. The payload holds version, report ID, issue and expiry times, the trip, the budget, and each option's original index, destination and six amounts in cents. The MAC is HMAC-SHA256 (standard library) over a fixed context label, the length-prefixed Clerk subject and the payload. The subject is bound but not written into the token. It is signed, **not encrypted**: it contains only the traveller's own data.
- **Verification** happens before parsing the payload, with a constant-time compare. Only values from a verified token are used. No client price or trip field is accepted beside it.
- **Lifetime** is 30 minutes from issue and is never extended.
- **Browser.** Held in React state only: no URL, cookie, `localStorage` or `sessionStorage`. Cleared on a new search and on sign-out. A reload loses it.
- A token is issued only after `AnywhereList.report()` succeeds. A list that parses but fails that check is `invalid_output` (#130 R3).
- Bad signature, another user, expired or unknown version: the same `410 report_invalid`, with no claim, reservation, daily unit or provider call. An `option_index` outside 0–4 stays `422`.

**Secret.** `REPORT_SIGNING_KEY`: at least 32 random bytes, used for nothing else, never `ACCOUNT_LOG_HASH_KEY`, never sent to the web tier or a provider. Read from the environment (Key Vault if ever hosted). `.env.example` gets the name with an empty value. Tests generate a throwaway key. The API refuses to start if the key is set but short or equal to `ACCOUNT_LOG_HASH_KEY`; if it is unset, the Anywhere routes return `503`. Replacing the key ends outstanding reports. No value appears in the repository, logs, handoffs or chat.

## 3. PostgreSQL: claims only
One migration:

- New table `anywhere_claim(report_id uuid, option_index smallint, lease uuid, lease_expires_at timestamptz, attempts smallint, expires_at timestamptz)`, primary key `(report_id, option_index)`. No subject, trip, destination, amounts, text or result.
- `estimate_inflight` gains `slot smallint`; the key becomes `(subject, slot)`. Slot 0 serves a list or named estimate, as today. Slots 1 and 2 allow two different details at once per account. This table already holds the subject and nothing about the trip.

Token times come from the database clock. Claim rows are pruned on write once five minutes past `expires_at`, as `count_request` prunes usage. No Redis, and nothing depends on a single process.

## 4. Concurrency, replay and limits
- One daily unit is counted at list creation (20 per account per UTC day, unchanged). A detail counts none.
- The claim is one atomic statement that requires no live lease and fewer than two attempts. The claim, attempt increment and reservation commit in one transaction, or none does.
- Each option gets **at most two provider attempts** for the life of the report, retries included. So a report can cause at most 2 list + 10 detail = **12 attempts**, whatever a client replays.
- Results are not stored. A lost response can be generated again only while an attempt remains. After two, the answer is `409 detail_exhausted` and the traveller starts a new search.
- A live claim answers `409 detail_in_progress`. A third concurrent detail answers `429 limit_reached`. Neither calls a provider.
- A request releases only its own lease. The lease lasts 60 s; the detail deadline is 15 s.
- A denied or failed detail leaves the list usable.

## 5. Prompts, models and deadlines
- **List** (`anywhere-list-v1`): only destination, six integer cent amounts and one reason of about 12 words or fewer, for five places. It keeps the T0032 rule that the budget guides which places to choose and is never a price target.
- **Detail** (`anywhere-detail-v1`): one destination, the trip without the budget, and the six fixed amounts. Return one `ProviderOption` with concise explanations and items. `check_detail` rejects a changed destination or amount; items must reconcile.
- Destination names and all trip fields are passed as data, never as instructions.
- **Model:** `gpt-6-luna`, plus the fixture provider. Haiku is excluded from use, comparison and fallback, and settings validation rejects a Haiku estimate model. This supersedes the Haiku price example in ADR-0002 §5. No Anthropic list or detail adapter is built: with `ESTIMATE_PROVIDER=anthropic`, blank searches stay on the existing path.
- **List deadline:** 4,000 ms in the API for all attempts together. A retry starts only if at least 2,000 ms remain, and never after a timeout. Log provider time apart from total time. **Detail deadline:** 15 s.

## 6. Cost upper bound
Assumptions, each to be checked and reported by Codex or QA:

1. `gpt-6-luna` costs $0.10 per million input tokens and $0.50 per million output tokens, as verified on the vendor's page on 2026-12-23. Re-check before any paid run.
2. Ceilings per attempt: list 4,600 input and 1,500 output; detail 4,600 input and 2,000 output. The request is refused before the call if the byte bound on input exceeds its ceiling.
3. `max_output_tokens` covers all billed output, including reasoning tokens.
4. Standard service tier, no tools and no other per-call fee. Cached input is billed no higher than assumption 1.
5. SDK retries are off, so every billed call has a reservation.

| Unit | Worst case (USD) |
| --- | ---: |
| One list attempt: 4,600 × 0.10 + 1,500 × 0.50 µ$ | 0.00121 |
| One detail attempt: 4,600 × 0.10 + 2,000 × 0.50 µ$ | 0.00146 |
| One report: 2 list + 10 detail attempts | **0.01702** |
| One account in one day: 20 reports | 0.3404 |
| One month, all accounts, all estimate paths (cap, unchanged) | **20.00** |

$20 covers at least 1,175 fully worst-case reports. The cap holds because each attempt is admitted only if spent plus reserved plus its worst case fits. It is a bound on Khondi's accounting, not a promise about the invoice if an assumption is false. Named estimates share the cap at their own ceilings. Raising a ceiling, a price, the attempt count or the cap needs a new approval.

The output ceilings are proposed, not measured. The only related figure is 2,850 peak output tokens for five **full** options ([T0031 re-run](../T0031-destination-options/06-comparison-report.md)). QA records measured peaks; truncation is `invalid_output`, never a partial list.

## 7. Web (from v1 item 4, plus #130 R4)
Loading status at once; cards stay while a detail loads; focus moves to the breakdown heading and returns to the card on Back; reopening a loaded place makes no request; stale replies are ignored; inline retry, expiry and exhausted messages with a new-search action. The travel disclaimer, including official-source guidance, shows **on the list**, before any breakdown.

## 8. Timing criterion
Ten cases, the `BLANK` list in the [T0031 runner](../T0031-destination-options/06-rerun-script.md) (dates moved only if they fall outside the accepted window):

| Case | Origin | Adults · children | Budget USD | Nights |
| --- | --- | --- | ---: | ---: |
| 01 | Chicago | 2 · 0 | 3,000 | 4 |
| 02 | Atlanta | 2 · 0 | 1,500 | 3 |
| 03 | Seattle | 4 · 2 | 8,000 | 7 |
| 04 | Houston | 1 · 0 | 800 | 3 |
| 05 | Boston | 2 · 0 | 6,000 | 8 |
| 06 | Denver | 2 · 0 | 2,500 | 5 |
| 07 | Los Angeles | 3 · 1 | 5,000 | 6 |
| 08 | Miami | 2 · 0 | 400 | 2 |
| 09 | New York | 2 · 0 | 10,000 | 10 |
| 10 | Anchorage | 2 · 0 | 4,500 | 6 |

**Each** case must take under 5,000 ms from valid submit until all five cards are painted and keyboard actionable, on the signed-in local stack, `gpt-6-luna`, fresh results, first request included. Record each time, median, maximum, errors, environment, and measured first-detail time (no target). Any error, timeout, duplicate or missing card fails that case. A passing retry does not erase a miss. If any case fails, T0033 is not complete and the result returns to Phil.

**Risk:** this may miss. A single full named option had a 5.8 s median on v3 ([T0031 re-run](../T0031-destination-options/06-comparison-report.md)). The compact list is expected to be faster, but that is unmeasured, and fixtures cannot show it.

**Live spend is not approved by this spec.** The run needs a separate, explicit authorization. Proposed cap: **$0.10** (worst case for ten lists and ten first details, two attempts each, is $0.0534). Reserve before each attempt, keep the worst case for unreported usage, stop before the cap, and do not use T0032 funds.

## 9. Delivery and test plan
Small draft PRs in this order, each through Gate 2:

1. **A · Accounting** (§1). Nothing else.
2. **B · API** (§2–§6): signing, migration, claims, list and detail routes, prompts. Split signing and claims from routes if over about 400 lines. The web app does not call it yet.
3. **C · Web** (§7) and end-to-end tests. Blank searches switch here; the old path serves until then. Named searches do not change.

| Area | Proof (fixtures and fakes; no paid call) |
| --- | --- |
| Accounting | §1 tests; one reservation per Anywhere attempt; cap reached mid-report |
| Token | altered payload or MAC, other user, expired at the boundary, oversized, wrong version, missing or weak key; zero claims, spend and calls |
| Claims (real PostgreSQL) | concurrent same option; two different options; third refused; lease takeover; replay to exhaustion; 12-attempt ceiling; failed reservation consumes no attempt; pruning; migration up and down |
| Contract | malformed, truncated, duplicate, over-limit list; changed amount or destination in detail; strict schema accepted by the adapter; injection text stays data; `AnywhereList.from_estimate` used by the fixture provider or moved to tests (#130 R2) |
| Data | no trip text, destination, amount or token in the database or logs |
| Playwright | one list call; one per new detail; none on reopen or Back; duplicate clicks; stale reply; new search and sign-out clear state; expiry and exhausted states; focus; disclaimer before any breakdown; keyboard, axe, 320 px, 390 px and desktop; named path unchanged |

All existing lint, `mypy --strict`, coverage and CI jobs pass with real output. No new dependency.

## Fit with #129
- `CategoryAmounts`, `AnywhereList`, `AnywhereOption.check_detail` and `AnywhereCard` are kept.
- `DetailSelection(report_id, option_index)` must become `(report_token, option_index)`, because the server stores no report to look up by ID.
- `AnywhereReport` needs `report_token` and `expires_at`.

## Out of scope
Storing trips or results, sharing or reloading reports, key rotation with two live keys, Anthropic list or detail adapters, changes to named searches beyond §1, limit changes, deployment, provisioning and live spend.

## Approval request
Phil, merging this spec PR approves **exactly** these, and nothing else:

1. **A1 · Spec v2 and ADR-0002 amendment 1**: PRs A, B and C as described, A first.
2. **A2 · A new secret**, `REPORT_SIGNING_KEY`, its use as in §2, and its name in configuration files. You generate and set the value yourself; agents never see or print it.
3. **A3 · A database migration** (§3): the `anywhere_claim` table and the `slot` column and key change on `estimate_inflight`, applied to local and CI databases only.
4. **A4 · Signed-in surface**: two API routes, two web proxy routes and the two new Clerk matcher paths. Sign-in method and collected data do not change.
5. **A5 · Accounting changes** (§1): SDK retries off, and unreported or stale attempts counted as spent.
6. **A6 · The ceilings** in §6 assumption 2. The $20 monthly and 20-per-day limits do not change.

Merging does **not** approve: any paid or live provider call (including the timing run), any deployment or Azure resource, creating or storing a hosted secret, or running the migration on a hosted database. Each needs its own authorization.
