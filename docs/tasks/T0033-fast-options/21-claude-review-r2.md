# T0033 · Signed reports and claims (B1) · Claude review and QA · round 2

| Field | Value |
| --- | --- |
| Task | T0033-fast-options |
| Step | 21 · Code review and QA of part B1 (spec v2 sections 2–4) |
| Author | Claude (code reviewer and senior QA; did not write the code) |
| For | The merging Claude |
| Date (UTC) | 2026-12-24 19:54 |
| PR | #138 (draft) |
| Commit reviewed | d85238b1d5f1f802febd1cdac6142e565d72d94d |
| Responds to | `19-codex-rework-b1-r1.md` |
| Verdict | Code review `APPROVE_FOR_MERGE`; QA `QA_PASS` |

Round 1 was posted as [a PR comment](https://github.com/phuc-minu/Khondi/pull/138#issuecomment-8044165427) on `7938cbe`.

## Findings
| ID | State | Verified how |
| --- | --- | --- |
| R1a (blocking, Q10): no test for an altered payload | Closed | With `payload` removed from the MAC input, `test_report_mac_binds_well_formed_trip_and_prices` fails (1 failed, 3 passed) |
| R1b (blocking, Q10): no test for a wrong version | Closed | With `version: int`, `test_report_rejects_correctly_signed_version_two` fails (1 failed, 3 passed) |

No new finding. The rework changes one test file and the task records, no application code.

Note, not a finding: a retry whose own lease has expired would answer `detail_exhausted`. The detail deadline (15 s) is shorter than the lease (60 s), so the routes in part B2 do not reach it.

## Code review
- Token: the MAC covers a context label, the length-prefixed subject and the payload, is compared in constant time before parsing, and expires at exactly 30 minutes. Failures share one `410`.
- Claims: claim, attempt, slot and reservation commit together or not at all. A denial still commits stale accounting and pruning.
- Migration 0003 stores no subject, trip, destination, amount or token in `anywhere_claim`.
- `REPORT_SIGNING_KEY` appears by name only, with an empty example value. No dependency or CI change. The PR body uses `Refs`.

## QA results
Local: Windows, Python 3.12, disposable PostgreSQL 17 on loopback, no Redis, no Docker, no provider calls.

| Suite | Status | Evidence |
| --- | --- | --- |
| `test_report_state.py`, `test_report_claims.py` | PASS | 7 passed |
| Mutations on `7938cbe` application code, unchanged since | PASS | caught: subject out of the MAC, expiry boundary, third attempt on claim, third attempt on retry, third slot, no pruning, live lease taken over |
| Lint, strict types, full backend, Redis tests, frontend, e2e, images, stack | PASS in CI | [run 51654911683](https://github.com/phuc-minu/Khondi/actions/runs/51654911683), all nine required checks |

Replay evals and live calls: not run. There is no UI in this part.

## Next step
Merge, then retarget #139 to `main` and review it again on its new head.
