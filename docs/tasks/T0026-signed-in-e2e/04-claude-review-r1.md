# T0026 · Signed-in budgeting end-to-end verification (Part A) · Claude review and QA · round 1

| Field | Value |
| --- | --- |
| Task | T0026-signed-in-e2e |
| Step | 4 · Code review and QA, round 1 |
| Author | Claude (code reviewer and senior QA) |
| Date (UTC) | 2026-12-23 |
| PR | #117 |
| Commit reviewed | 927d7288e7b9b5941c982d5e718d9813c54b5088 |
| Responds to | `03-codex-handoff.md` |
| Verdict | `APPROVE_FOR_MERGE` (Part A only) |

## Summary
Part A matches spec v1. The diff is tests, one CI step and a counting endpoint in the e2e stub. No product code changed. No provider key is read in CI.

## Findings
| ID | Severity | Rule | File | Problem | Fix |
| --- | --- | --- | --- | --- | --- |
| R1 | non-blocking | spec | `01-spec.md` | The spec lists `/privacy` as a public page; it returns 404. The tests rightly cover the pages that exist. This is my spec error. | None. Spec corrected by this record. |
| R2 | non-blocking | Q2 | `frontend/e2e/budget.spec.ts` | The expired-token test waits for the real token to expire (about a minute), lengthening the e2e job. | Accepted: it proves expiry against the real verifier. Revisit if the job gets slow. |

| R3 | fixed | Q9 | `backend/tests/stack/test_budget_estimates.py` | Automated review found the new stack test fails on a developer's local stack (missing CI-only signing pair), and a first skip-based fix was rejected by diff-hygiene (Q9 bans skips). | Fixed by me in `1a25088` then `927d728`: the test carries a `fixture_stack` marker; the stack conftest leaves it out locally and raises in CI if its setup is missing; `local-setup.md` documents it. The review thread is resolved. Codex's original head was `ccd2f51`. |

## Review
- Test-only signing pair: generated per run with `openssl`, written to the runner temp directory, never committed, and unrelated to any Clerk or provider key. The stack job sets `ESTIMATE_PROVIDER=fixture`, so no provider call is possible there.
- The stack test proves, against the real stack: no token, wrong authorised party and expired token each get 401 and add no spend; one valid request succeeds and records usage and spend exactly; the second hits the daily limit; reservations are cleared; and the API logs contain no submitted trip text.
- The e2e changes prove that a missing or malformed session reaches the stub zero times (counted per unique origin), that public pages make no estimate or `/api` request, and add focus, 390 px layout and the expired-token case.
- No test weakened or skipped; no CI setting loosened.

## QA evidence
Quality gates run [51455986962](https://github.com/phuc-minu/Khondi/actions/runs/51455986962) on the reviewed SHA: all nine required checks passed, including `e2e` (signed-in Playwright and axe) and `stack`. Codex's local run (176 backend tests at 93.01% coverage, lint, types, 112 unit tests) is in the handoff.

## Verdict
`APPROVE_FOR_MERGE` for Part A. Issue #96 stays open until Part B (the capped live smoke) is recorded and `e2e` passes on `main`.
