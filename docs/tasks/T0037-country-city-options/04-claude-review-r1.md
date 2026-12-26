# T0037 · Five city options for a country · Part A (API) · Claude review and QA · round 1

| Field | Value |
| --- | --- |
| Task | T0037-country-city-options |
| Step | 04 · Code review and QA, Part A, round 1 |
| Author | Claude (code reviewer and senior QA) |
| For | The merging Claude |
| Date (UTC) | 2026-12-26 15:31 |
| PR | #150 |
| Commit reviewed | `ee854953f746bb0b95dbb8442e9fe70128d094a7` |
| Responds to | `03-codex-handoff.md` |
| Verdict | `APPROVE_FOR_MERGE` |

## Summary
Part A matches [spec v1](01-spec.md) section A. A destination on the report route selects `country-list-v1`; everything else reuses the existing list, signing, limits and order.

## Findings
| ID | Severity | Rule | Where | Problem | Required fix |
| --- | --- | --- | --- | --- | --- |
| R1 | non-blocking | Q7 | `AnywherePrice.check_detail` | The breakdown must repeat the city name exactly. Now that the request also carries the country, the model could answer "Valencia, Spain", which would be refused and retried | None now. The prompt already says to copy the destination. The approved live run opens one breakdown per country and will show whether it happens |

In fixture mode a country search returns the normal incomplete-list error, because the fixture has worldwide places only. This is the honest result and affects no live path.

## Code review checklist
- [x] Matches spec section A, nothing extra; 422 for a named destination on this route is replaced as approved (Q1)
- [x] Small and focused, with the shared prompt text in one place (Q2, Q3, Q11)
- [x] No stubs, dead code, suppressions or dependency (Q4, Q5, Q8, Q12)
- [x] The country-name check uses the existing name normalization and retry path (Q7)
- [x] Tests fail when the rules are broken (Q9)
- [x] The handoff gives real output and lists what was not run (Q10)
- [x] The destination is passed only as JSON data. Logs contain no country, city or typed text. No secret or gate change (Q14 to Q16)
- [x] Ceilings, prices, deadline, limits, token format and lifetime unchanged

## QA results
Run on clean exports of the reviewed commit with a throwaway PostgreSQL 16.16 container.

| Suite | Command | Status | Evidence |
| --- | --- | --- | --- |
| Anywhere API, database-backed | `pytest --no-cov tests/test_anywhere_api.py` | PASS | `37 passed in 62.26s` |
| Provider, named estimates, contract | `pytest --no-cov tests/test_anywhere.py tests/test_estimate_api.py tests/test_budget_contract.py` | PASS | `63 passed in 66.49s` |
| Lint and format | `ruff check .`, `ruff format --check .` | PASS | `All checks passed!`, `59 files already formatted` |
| Strict types | `mypy --strict .` | Not run here | Local tool install is broken. Covered by the CI backend job |
| Full suite with coverage, Playwright, images, stack | CI | See merge gate | Checked immediately before merge |

| Deliberate change | Result |
| --- | --- |
| Country search uses the worldwide prompt | 2 failed |
| Country name compared without normalization | 1 failed |

Codex separately showed that dropping the country from the breakdown and changing the blank request each fail a test.

## Acceptance criteria, Part A
| # | Verified how | Result |
| --- | --- | --- |
| 2, 3 | Replay of five Spanish cities, including all over budget | pass |
| 4 | Digests of the full request bodies for blank list, blank breakdown and named estimate, captured from `main` | pass |
| 6 | Country name, too few, duplicate, malformed and timed-out lists return no cards. Wording is Part B | pass for the API |
| 7 | Country present in all ten breakdown attempts; altered report refused with no AI call | pass |
| 8, 9 | Typed instructions stay data; worst case settles at 17,020 microdollars; logs checked | pass |
| 1, 5, 10, 11 | Part B | not applicable |
| 13 | Live run after Part B | pending |

## Next step
The merging Claude completes the merge gate in `05-merge-record.md`.
