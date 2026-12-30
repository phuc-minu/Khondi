# T0038 · Country search polish · Claude review and QA · round 1

| Field | Value |
| --- | --- |
| Task | T0038-country-polish |
| Step | 04 · Code review, QA and design check, round 1 |
| Author | Claude (code reviewer, senior QA and designer) |
| For | The merging Claude |
| Date (UTC) | 2026-12-30 21:48 |
| PR | #160 |
| Commit reviewed | `2e0030cdaf8c159719d3b0eabaf1268716905f23` |
| Responds to | `03-codex-handoff.md` |
| Verdict | `APPROVE_FOR_MERGE` |

## Summary
The change matches [spec v1](01-spec.md). No finding blocks the merge.

## Findings
| ID | Severity | Rule | Where | Problem | Required fix |
| --- | --- | --- | --- | --- | --- |
| R1 | non-blocking | Q9 | `frontend/e2e/anywhere.spec.ts` | The `@fallback` test is defined only with `ESTIMATE_PROVIDER=anthropic`, which the CI `e2e` job does not set | Follow-up #161 |

## Code review checklist
- [x] Matches spec v1; nothing extra (Q1, Q2, Q3)
- [x] No stubs, dead code, suppressions or new dependency (Q4, Q5, Q8, Q12)
- [x] No API, prompt, limit or logging change; the API receives the same full country names (Q7, Q14, Q15)
- [x] Tests cover each name, the two questions, collisions and spacing (Q9, see R1)
- [x] The handoff says what was not run (Q10)
- [x] No CI, lint, type or coverage setting changed (Q16)

## QA results
| Suite | Command | Status | Evidence |
| --- | --- | --- | --- |
| Frontend unit, lint, types (clean checkout) | `npm test`, `npm run lint`, `npm run typecheck` | PASS | 429 passed; no lint or type errors |
| Country browser tests, fake API, local | `npm run e2e -- --grep @country` | PASS | 19 passed, 1 passed on retry (mobile small-countries test, unchanged by this PR; passed again when rerun) |
| Fallback browser test, local | `ESTIMATE_PROVIDER=anthropic npm run e2e -- --grep @fallback` | PASS | 2 passed |
| Signed-in browser tests in CI | [run](https://github.com/phuc-minu/Khondi/actions/runs/52845319974) | PASS | 174 passed |
| All nine required checks | [run](https://github.com/phuc-minu/Khondi/actions/runs/52845319974) | PASS | On the reviewed commit |

No paid provider call was made. The local browser tests used the Clerk development keys from the owner's local `.env`; no key was printed or recorded.

## Design check
Screenshots of "Which Trinidad?" at 390 px and 1280 px show the normal form gap above "Leaving from". The Playwright assertion checks the gap equals the row gap for Georgia and Trinidad, including at 320 px.

## Merge gate items
- [x] Reviewer session did not write this code
- [x] Designer fidelity check passed
- [x] Nothing on the hard boundary
- [x] PR body uses `Refs #153` with no closing keyword

## Acceptance criteria coverage
| # | Verified how | Result |
| --- | --- | --- |
| 1, 3, 4, 5 | Unit matrix and browser tests | pass |
| 2, 7, 8 | Signed-in Playwright, with axe and keyboard | pass |
| 6 | Browser error-message test in CI; fallback test locally | pass |
| 9 | All nine checks | pass |

## Next step
The merging Claude completes the merge gate in `05-merge-record.md`.
