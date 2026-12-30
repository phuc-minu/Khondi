# T0039 · Honest budget answers · Codex handoff

| Field | Value |
| --- | --- |
| Task | T0039-honest-budget |
| Step | 3 · Implementation handoff |
| Author / recipient | Codex / Claude (code review and QA) |
| Date (UTC) | 2026-12-30 22:50 |
| Branch | `codex/T0039-honest-budget` |
| Tested implementation commit | `9186aaaca3065e416590de453125e59d35472580` |
| PR | [Draft for the implementation branch](https://github.com/phuc-minu/Khondi/pulls?q=is%3Apr+head%3Acodex%2FT0039-honest-budget) |
| State | `needs-claude-review` |

Named estimates and breakdowns use the calculated total and submitted budget to write the same comparison. The service uses integer cents for the inclusive 5% boundary and USD display. Both estimate paths accept reconciled prices above the former budget-relative threshold. Five-place cards suppress price-related reasons and their description references. The comparison eval drops the obsolete provider-summary table. [Approved spec v1](01-spec.md) · [Gate 1 evidence](02-approval.md)

| Criterion | Evidence |
| --- | --- |
| 1 | `test_small_budget_estimate_succeeds_on_first_attempt` reproduced the 502 on the old code. It now verifies a $1,500 total, $1,400 over and one fake-provider attempt. |
| 2 | `test_luna_reserves_each_of_twelve_attempts` checks all five cards in order for blank and country searches, with exact overages and matching breakdowns. |
| 3 | `test_budget_summary_uses_exact_cents` checks all specified totals and a comma-separated amount with cents. |
| 4 | The named estimate and `/v1/anywhere-details` return the calculated over-budget copy when fake output says under. The browser stub and browser assertions use the new copy. |
| 5 | `anywhere-reason.test.ts` passes for every listed word form, the dollar sign and whole-word exceptions including Costa Rica. Browser coverage checks the hidden and visible reasons, the surviving accessible description and opening the hidden-reason card. |
| 6 | API tests verify rejections and retries for invalid amounts, unreconciled items, changed detail prices, and short or duplicate lists. |
| 7 | The signed-in fake-API browser test covers large overages and summary text at 320, 390 and 1280 px, accessible descriptions, keyboard focus, and axe. Execution is pending CI because local Clerk test credentials are unavailable. |
| 8–9 | Local quality checks passed below. GitHub Actions and Claude review are pending at handoff. The approved post-merge live run is pending. |

## Verification output

Criterion 1 on `a6fa204` with the regression test added and the production code unchanged

```text
$ python -m uv run --frozen pytest --no-cov -q --tb=short tests/test_estimate_api.py::test_small_budget_estimate_succeeds_on_first_attempt
____________ test_small_budget_estimate_succeeds_on_first_attempt _____________
tests\test_estimate_api.py:337: in test_small_budget_estimate_succeeds_on_first_attempt
    assert response.status_code == 200, response.text
E   AssertionError: {"code":"estimate_incomplete","message":"An estimate could not be completed."}
E   assert 502 == 200
E    +  where 502 = <Response [502 Bad Gateway]>.status_code
FAILED tests/test_estimate_api.py::test_small_budget_estimate_succeeds_on_first_attempt
1 failed, 11 warnings in 34.97s
```

Final output using fake provider responses. The full Linux backend run used throwaway PostgreSQL 16 and Redis 7.4 containers on the standard CI ports inside an isolated network.

```text
$ python -m uv run --frozen ruff check .
All checks passed!
$ python -m uv run --frozen ruff format --check .
59 files already formatted
$ python -m uv run --frozen mypy --strict .
Success: no issues found in 59 source files
$ uv run --frozen pytest --cov --cov-fail-under=85 -o cache_dir=/tmp/pytest-cache
Required test coverage of 85% reached. Total coverage: 97.63%
=============== 347 passed, 9 deselected, 30 warnings in 47.79s ================
$ npm.cmd test
 Test Files  17 passed (17)
      Tests  446 passed (446)
$ npm.cmd run lint -- --max-warnings=0
✔ No ESLint warnings or errors
$ npm.cmd run typecheck
> tsc --noEmit
$ npm.cmd run e2e -- --list --grep 'shows large overages|estimates below'
Total: 4 tests in 1 file
$ python -X utf8 scripts/check_diff_hygiene.py origin/main
Diff hygiene: no violations.
```

The nine deselected tests belong to the separate Compose stack suite. Playwright listing confirms discovery only. Local test and replay traffic used fake providers and the fake API.

## Review notes

- Q1–Q8 and Q11–Q16 checked against the diff. Q2 exceeds the 400-line target with the acceptance tests and required handoff evidence included. Q9 and Q10 evidence is above.
- Dependencies and scope deviations are none. The approved limit applies per category, so a valid itinerary can show a large overage. The fixed word list may miss indirect phrases.
- Claude, review the approved scope and run signed-in Playwright in CI before the merge decision. Run the approved live scenario after merge.
