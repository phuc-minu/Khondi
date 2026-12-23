# T0026 · Signed-in budgeting end-to-end verification and live smoke · Spec

| Field | Value |
| --- | --- |
| Task | T0026-signed-in-e2e |
| Step | 1 · Spec (Gate 1 proposal, under ADR-0002 v2) |
| Author | Claude (architect) |
| For | Phil (approval), then Codex (implementation) |
| Date (UTC) | 2026-12-23 |
| Spec version | v1 |
| Related | issue #96, epic #94; T0021–T0025, T0028, T0029; [ADR-0002 v2](../../architecture/ADR-0002-signed-in-ai-budgeting.md) |

## Decision this spec records
- **Live model:** `openai / gpt-6-luna`, chosen by the owner on 2026-12-23 from the [decision note](../T0029-openai-adapter/05-model-decision.md). Fallback `claude-sonnet-5-5`.
- **Two parts, two owners.** Part A is Codex work: the end-to-end suite, with deterministic fixtures, no key and no paid call. Part B is the paid live smoke: Claude runs it on the owner's local stack, because it uses the owner's key. Codex never touches a key.

## Scope
**Part A · Verification suite (Codex; CI; no network beyond the stack, no provider key)**

1. **Audit first.** Map each item below to the existing tests in `frontend/e2e`, `backend/tests` and `backend/tests/stack`. Add only what is missing. The handoff has the table.
2. **Playwright, signed-in flow** (Clerk test helpers, as in `account.spec.ts`; the provider is the existing fixture stub or `ESTIMATE_PROVIDER=fixture`):
   - signed-out `/` → `/login`; signed-in `/` and `/login` → `/home`;
   - successful sign-in → Home; Home navigation keeps working; sign-out → `/login`;
   - signed-out `/budget` → `/login?redirect_url=/budget`, then back to `/budget` after sign-in;
   - direct public links (`/about`, `/plan`, `/privacy` and the others that are public today) open with no session and make no AI or estimate request;
   - **a missing, expired or invalid Clerk session never causes a provider call.** The test counts calls at the stub or provider fixture and expects zero, and checks the user sees the sign-in path, not an error page.
3. **Estimate path, deterministic.** From `/budget`: a successful estimate, each typed error state (daily limit, in flight, paused, timeout, rate limited, unavailable, incomplete estimate, invalid input), the AI-estimate label, keyboard-only completion, focus management on results and errors, and 320 px and 390 px widths with no horizontal scroll. Existing coverage counts; do not duplicate it.
4. **Backend stack test** (`backend/tests/stack`, fixture provider): with a test-signed JWT, one estimate succeeds and records usage and spend; a second request over the daily limit gets the daily-limit error; a request with no token or a wrong authorised party is rejected before any provider call. Logs from the run contain no trip text.
5. **CI wiring.** Everything runs in the existing `e2e` and `stack` jobs. If a job needs `CLERK_JWT_KEY` and `CLERK_AUTHORIZED_PARTIES`, read them from repository **Variables** (they are a public key and an origin, not secrets). Do not read any provider key in CI.
6. **Release QA record.** Codex's handoff lists the commands and results. Claude then records an independent review and QA against the release commit (`04-claude-review-r1.md`).

**Part B · Paid live smoke (Claude, after Part A merges, on the owner's local stack only)**

1. Stack at the release commit with `ESTIMATE_PROVIDER=openai`, `gpt-6-luna`, prices 0.10 / 0.50, signed in as the owner through Clerk's development instance.
2. **At most 5 real estimates, hard cap $0.25 in total.** At the measured peak, each call costs well under one cent; the cap is a ceiling, not a target.
3. Check: each estimate returns valid, labelled output; the usage and spend tables reconcile with the provider's reported usage; the daily-limit counter moves; no prompt, trip text, response text or key appears in the API logs or traces; the vendor's console shows the same calls.
4. The result goes into `docs/tasks/T0026-signed-in-e2e/` as a record with run date, count, cost and pass or fail. No key, token or trip text is recorded.

**Out of scope:** Azure, hosting or deployment, federation credentials, any live call outside Part B, new product features, changing the model, prompt or limits (a prompt change bumps `PROMPT_VERSION`).

## Acceptance criteria
1. Every flow in Scope 2–4 has a passing automated test in CI, with the audit table showing which are new.
2. A request with no valid session makes zero provider calls, proven by a test.
3. CI contains no provider key and makes no paid call. `ruff`, `mypy --strict`, `pytest --cov --cov-fail-under=85`, the frontend checks, axe and every required job pass, with real output in the handoff (Q10).
4. Part B ran within the $0.25 cap with the checks in Part B 3 all holding, or the failure is recorded and issue #96 stays open.
5. Issue #96 is closed only after `e2e` passes on `main` for the release commit and the Part B record exists.

## Owner actions (hard boundary; not done by agents)
1. Add GitHub repository **Variables** `CLERK_JWT_KEY` (the development instance's public key) and `CLERK_AUTHORIZED_PARTIES` (`http://localhost:3000`) if Codex's handoff says the stack job needs them. These are not secrets.
2. Merging this spec **authorises Part B**: at most 5 live estimates, $0.25 total, on your local stack with your own `OPENAI_API_KEY` in the git-ignored `.env`. It does not authorise any hosted use, deployment or other paid call.
3. Keep your OpenAI project key's monthly limit at or below the O4 cap ($20).

## Size
Mostly tests: roughly 300–500 lines, little or no product code. One PR. Codex says so if it is larger.

## Approval request
Phil, please merge this spec PR to approve **T0026 spec v1**, including the live smoke in Part B (at most 5 estimates, $0.25). Codex will not start before then.
