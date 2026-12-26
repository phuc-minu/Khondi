# T0037 · Five city options for a country · Part B (web) · Claude review and QA · round 1

| Field | Value |
| --- | --- |
| Task | T0037-country-city-options |
| Step | 07 · Code review, QA and design check, Part B, round 1 |
| Author | Claude (code reviewer, senior QA and designer) |
| For | The merging Claude |
| Date (UTC) | 2026-12-26 16:26 |
| PR | #152 |
| Commit reviewed | `7fb37da7e5458ec116504b017d61cc9b06e14089` |
| Responds to | `06-codex-handoff.md` |
| Verdict | `APPROVE_FOR_MERGE` |

## Summary
Part B matches [spec v1](01-spec.md) section B. The country file holds 201 entries (193 UN members and the eight additions), and its 25 single-estimate countries are the ones in B2. This review was written after all nine required checks passed on the reviewed commit.

## Findings
| ID | Severity | Rule | Where | Problem | Required fix |
| --- | --- | --- | --- | --- | --- |
| R1 | non-blocking | Q1 | `countries.ts` | Britain, Bosnia, Trinidad, Macedonia and the two Congo names without "the" have no alias, so they give one estimate. The spec accepts this fallback | Follow-up #153 |
| R2 | non-blocking | Design | `BudgetPlanner.tsx` | The answer buttons touch the "Leaving from" label below them | Follow-up #153 |
| R3 | non-blocking | Q12 | `package-lock.json` | `npm audit` reports a critical advisory in cross-spawn, reached only through ESLint. It was already on `main` and this PR changes no dependency | Follow-up #154 |

## Code review checklist
- [x] Matches spec section B, nothing extra (Q1)
- [x] Size over 400 lines comes from the country data and tests; the logic is small and reuses existing components (Q2, Q3, Q11)
- [x] No stubs, dead code, suppressions or dependency (Q4, Q5, Q8, Q12)
- [x] The server route checks the country itself and keeps sign-in, size and body validation (Q7)
- [x] Tests fail when the rules are broken (Q9)
- [x] The handoff reports its local failures and what was not run (Q10)
- [x] Logs hold only outcome and status (Q14 to Q16)

## QA results
| Suite | Command | Status | Evidence |
| --- | --- | --- | --- |
| Frontend unit, clean export | `vitest run` | PASS | `419 passed`: the PR's 418 and one temporary audit |
| Place-name audit, 359 cities, states and regions | `countryQuestion` on each | PASS | Four questions, all within rule B4: Columbia, Angora, Romana, Guiana. Each lets the traveller keep the typed text |
| All nine required checks | [Run 51974072627](https://github.com/phuc-minu/Khondi/actions/runs/51974072627) | PASS | Includes signed-in Playwright. Codex's four local browser failures under load did not occur there |

| Deliberate change | Result |
| --- | --- |
| Typo question asked when two countries match | 1 failed |
| Server route accepts any destination for five cities | 8 failed |

Codex separately broke the question, the small-country routing and the heading, and a test failed for each.

## Design check
Screenshots at 1280 px and 390 px of the list, the question and the failure message use the existing type, buttons, colours and cards. The wording matches B5. R2 is the only difference and is cosmetic.

## Acceptance criteria, Part B
| # | Verified how | Result |
| --- | --- | --- |
| 1, 2, 3 | Unit matrix, route tests and signed-in Playwright | pass |
| 4 | Blank body compared in full; other places use the existing route | pass |
| 5 | Playwright checks each answer: no request before the second submit, fields kept, focus | pass |
| 6 | Short, duplicate, malformed and timed-out lists | pass |
| 8 | Text with instructions gets one estimate and is refused by the list route | pass |
| 10 | Required places and the audit above | pass |
| 11 | Playwright with axe at 320, 390 and 1280 px | pass |
| 12 | All nine checks | pass |
| 13 | Live run after merge | pending |

## Next step
The merging Claude completes the merge gate in `08-merge-record.md`.
