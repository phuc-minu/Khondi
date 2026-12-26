# T0035 · Show affordable places first · Claude review and QA · round 2

| Field | Value |
| --- | --- |
| Task | T0035-affordable-first |
| Step | 07 · Code review and QA, round 2 |
| Author | Claude (code reviewer and senior QA) |
| For | The merging Claude |
| Date (UTC) | 2026-12-25 18:36 |
| PR | #148 |
| Commit reviewed | `9a730b9039bb80ca3c16bb7a755955faaae93098` |
| Responds to | `06-codex-rework-r1.md` |
| Verdict | `APPROVE_FOR_MERGE` |

## Summary
Both blocking test findings are fixed. Production code is unchanged since round 1. This review replaces the round 1 approval, which was withdrawn on the PR because CI failed: the database-backed test had not been run before approving, and the review wrongly said the replay covered a reordered list.

## Findings
| ID | Status | Evidence |
| --- | --- | --- |
| R1 (non-blocking) | Accepted as is | The key states the product rule directly |
| R2 (blocking) | Fixed | Provider totals now sort to indices `[3, 2, 0, 4, 1]`. The replay opens every card and matches destination, total and categories |
| R3 (blocking) | Fixed | Both browser specs take the first and second places from one shared expected order. Assertions are as strict as before |

No new findings.

## QA results
Local runs used a clean export of `9811d7f` and a throwaway PostgreSQL 16.16 container. `backend/` and `frontend/` are identical in `9811d7f` and the reviewed commit; only task documents differ.

| Suite | Command | Status | Evidence |
| --- | --- | --- | --- |
| Order, contract and database-backed API tests | `pytest --no-cov tests/test_anywhere_api.py tests/test_anywhere.py tests/test_estimate_api.py tests/test_budget_contract.py` | PASS | `88 passed, 11 warnings in 90.71s` |
| Deliberate change: renumber cards after sorting | `pytest --no-cov tests/test_anywhere_api.py -k twelve_attempts` | Caught | `assert 'New Orleans' == 'San José, Costa Rica'`, 1 failed; the unchanged code passes |
| Signed-in Playwright, images, stack, all other jobs | CI on `9811d7f` | PASS | [Run 51818339511](https://github.com/phuc-minu/Khondi/actions/runs/51818339511), all nine required checks |
| Same jobs on the merging head | CI | See merge gate | Checked immediately before merge |

Lint, types, frontend unit tests and the offline browser run are Codex's results in the rework file; they were not repeated locally this round and are covered by CI.

## Acceptance criteria
Criteria 1 to 4 and 6 passed in round 1 and their code is unchanged. Criterion 5 passes with the corrected replay. Criteria 7 and 8 pass on `9811d7f` in CI.

## Next step
The merging Claude completes the merge gate in `08-merge-record.md`.
