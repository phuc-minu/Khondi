# T0033 · Anywhere in under five seconds · Claude review and QA · round 1, QA result and next-slice review

| Field | Value |
| --- | --- |
| Task | T0033-fast-options |
| Step | 5 · QA completion for round 1, and architecture/QA review for the next slice |
| Author | Claude (same code reviewer and senior QA as `04-claude-review-r1.md`; did not write the code) |
| For | The merging Claude, and the author of the next T0033 spec |
| Date (UTC) | 2026-12-24 14:28 |
| PR | #129 |
| Commit reviewed | 12e18da149ac7c668c9174883c01f3af3793350a |
| Responds to | `04-claude-review-r1.md` |
| Verdict | `APPROVE_FOR_MERGE`; QA `QA_PASS` |

## QA result
All nine required checks concluded `success` on `12e18da` in [run 51602911537](https://github.com/phuc-minu/Khondi/actions/runs/51602911537): `detect`, `diff-hygiene`, `repo-tooling`, `secret-scan`, `backend`, `frontend`, `images`, `e2e`, `stack`. This replaces the `BLOCKED` QA status in `04`.

| Suite | Status | Evidence from the job logs |
| --- | --- | --- |
| Backend | PASS | 214 passed, 9 deselected, coverage 94.02% |
| Frontend | PASS | 116 passed in 12 files |
| Playwright `e2e` | PASS | 4 passed (keyless), 138 passed |
| Compose `stack` | PASS | 9 passed, 214 deselected |

Local results and probes are in `04`. No user-facing file changed, so the Playwright run is regression evidence only. Live latency and replay evals were not run (paid, and no route uses the contract). Acceptance criteria 1, 2 and 4 stay open and 3 is partly covered; this pass is for the contract slice, not for T0033.

The non-blocking findings R1–R4 are tracked in [#130](https://github.com/phuc-minu/Khondi/issues/130). R5 needs no action.

## Correction to `04`, finding R1
`04` said I found no record of the pre-implementation review that `02-approval.md` mentions. There is one: a Claude review of the T0033 design, delivered on 2026-12-24 at about 05:00 UTC as part of the #126 review result, and not committed because a T0033 file on that branch would have voided the #126 verdict. So the approval record's statement that the review happened is correct. It covered a 30-minute lifetime, owner binding, coalescing, per-attempt reservations, list latency and tests.

Two things in it are **not** approved or done:
- It proposed storing report state and detail results in Postgres. ADR-0002 says trip inputs and results are not stored, and neither spec v1 nor anything else has changed that.
- It recommended a spec v2 addendum before implementation. None was written. This slice has no state, so it is unaffected.

## Architecture and QA review for the next slice
This is a recommendation, not Gate 1 approval. It replaces the storage design in the earlier review.

### Report state and lifetime
- Keep the report in the browser's memory as a **server-signed token** (HMAC-SHA256, standard library): report ID, owner subject, expiry of 30 minutes, trip, budget, and each option's original index, destination and six amounts. The server stores none of it. The server trusts only a token it signed, never prices or trip fields sent beside it.
- Publish a token only after `AnywhereList.report()` succeeds (R3).
- Never put the token or trip text in URLs, logs or persistent browser storage. Clear it on a new search and on sign-out.
- A small Postgres ledger holds only report ID, option index, claim lease, attempt count, completion flag and expiry. No subject, trip, destination, amounts or text. Prune expired rows as `count_request` does.
- Do not depend on Redis: draft #128 makes it optional for the API and leaves it out of the Azure workload. Do not depend on a single process.
- **Needs the owner:** the signing key is a new secret (hard boundary), and the ledger is a new table. Name both in a spec v2 or ADR-0002 amendment that Phil merges. Do not reuse `ACCOUNT_LOG_HASH_KEY`. A stored digest of the report would avoid the key, but it keeps a guessable derivative of trip data, so it would need the ADR amended too.

### Isolation, replay and coalescing
- Bad signature, other user, expired or unknown option: one generic error, zero provider calls, no reservation, no daily increment.
- One daily unit is counted at list creation. A detail needs a valid token and counts no further unit.
- Claim `(report, option)` atomically. A concurrent open of the same option gets "in progress" and makes no call; the client also joins its own duplicate opens. A stale lease can be taken over, and a request releases only its own lease, as `in_flight` does. Allow two different details in flight per account; the current one-lease-per-subject rule would refuse the second.
- Results are not stored, so a lost response means generating again. Bound it: at most 12 provider attempts per report (2 for the list, 10 across five details), whatever the client does.

### Retries and cost
- Reserve the worst case before **every** provider attempt. Turn off SDK-internal retries (`max_retries`) and retry in the service, so each attempt has its own reservation.
- Unknown usage, timeout or cancellation keeps the full reservation as spend. An expired reservation from a crashed process should move to spent; `reserve` currently releases it without charging.
- Give list and detail separate measured token ceilings, and state the worst-case dollars for a list plus five details in the spec. The monthly cap bounds spend; the daily report limit does not bound attempts by itself.
- A denied or failed detail leaves the list usable.
- List deadline about 4 s including retry, so the 5 s target can be met. Retry only when time remains, never after a timeout. Log provider time apart from total time.

### Tests required
- Real Postgres: cross-user, expired, altered token, unknown option, concurrent same and different options, one reservation per attempt, unknown usage, timeout for **each** adapter, cap reached mid-report, reconciliation failure, attempt ceiling, pruning, migration round trip.
- Data: no trip text, destination or amount in the database or logs.
- Playwright: one list call, one per new detail, none on reopen or Back; stale reply after switching; new search and sign-out clear state; focus return; disclaimer before any breakdown (R4); 320 px, 390 px, desktop, keyboard and axe; named-trip path unchanged.
- The ten-case live timing sample needs its own approved budget.

## Found outside this PR
**P1 (on `main`, medium, Q6): an OpenAI timeout settles at $0.** `service.generate` pre-sets the worst-case cost only for `anthropic`. When its 20-second timeout cancels an OpenAI call, `attempt.cost_microdollars` stays 0 and `settle` releases the reservation, although the provider may bill the call. That undercounts the monthly cap. Reproduced with a provider fake that raises `TimeoutError`:

```text
openai timeout settled microdollars: 0
anthropic timeout settled microdollars: 43000
```

#129 does not change this code, so it does not block it. It is not part of #130 and needs its own follow-up issue and fix, before the next slice reuses this accounting.

## Next step
Review and QA pass on `12e18da`. This file, `04` and the T0033 INDEX row are the only changes after it. The merging Claude proves the carry-over with the two `git diff` commands, waits for the required checks on the new head, writes the merge record and merges pinned to that head. Keep #94 and #130 open.
