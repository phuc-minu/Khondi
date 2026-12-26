# T0035 · Show affordable places first · Codex → Claude handoff

| Field | Value |
| --- | --- |
| Task | T0035-affordable-first |
| Step | 3 · Implementation handoff |
| Author | Codex (senior developer) |
| For | Claude (code review and QA) |
| Date (UTC) | 2026-12-25 16:38 |
| Branch | `codex/T0035-affordable-first` |
| Commit tested | `cf490e0cb7cc10f55162c9144f4cab067d8549f4` |
| PR | [Draft PR for this branch](https://github.com/phuc-minu/Khondi/pulls?q=is%3Apr+head%3Acodex%2FT0035-affordable-first) |
| State | `needs-claude-review` |

## What changed

- `anywhere.py` and `service.py` use one stable sort key. An affordable place appears before an over-budget place, and the lowest total appears first in each group. Ties retain provider order and cards keep their provider indices.
- `anywhere.ts` checks totals and provider indices for the new order. `budget-proxy.ts` returns HTTP 502 for a misordered report with the existing incomplete-estimate message from `budget-estimate.ts`, which `AnywhereResults.tsx` also uses.
- `budget-api-stub.mjs` serves the same order while preserving its original detail lookup. Backend, web, and browser tests check the new contract.

## Acceptance criteria

| # | Criterion | Done? | Evidence |
| --- | --- | --- | --- |
| 1 | $900 under, $200 under, then $20 over | Yes | `test_affordable_options_order` checks both server paths with all three amounts in one fixture. |
| 2 | Exactly on budget follows cheaper places within the affordable group | Yes | The same mixed case checks the position and `on` status on both server paths. |
| 3 | All five over budget appear cheapest first with their overages | Partial | The all-over unit cases pass for both paths. The Playwright test checks the price order and the displayed overage on all five cards. Browser execution is pending CI. |
| 4 | Equal totals retain provider order | Yes | Both server paths check a tie between distinct destinations. The web route also accepts stable ties and rejects reversed ties. |
| 5 | A sorted card opens its own place and total | Partial | The local compact-report test checks the original indices. The signed API integration test checks destination, total, and line amounts for all five cards. Playwright opens the cheapest card and checks its detail heading and total. Integration and browser execution are pending CI. |
| 6 | The old order becomes an incomplete estimate | Yes | The web route test receives the old list and expects HTTP 502 with `estimate_incomplete`. |
| 7 | Tab order matches visible order, with axe and the 320 px and 390 px layouts passing | Partial | `budget.spec.ts` checks each card in visual and keyboard order and runs axe and overflow checks at both widths. Playwright discovered the tests. Browser execution is pending CI. |
| 8 | Lint, type checks, coverage and CI pass with real output, with no new dependency | Partial | Local lint, type checks, unit suites and diff hygiene passed. Full coverage and hosted CI are pending. No dependency changed. |

## Commands run and real output

The branch was rebased onto `da4ec89842376b4b7d7d69710bf2642087cfe689` after the T0033 timing record landed on `main`. Only task documentation changed in that rebase. The passing commands below ran on the implementation SHA in the header.

Before the implementation, the corrected fixture failed on both mixed-budget paths. Both all-over cases already passed because the earlier distance ordering and the new order agree when every place is over budget.

```text
$ .\.venv\Scripts\pytest.exe -q --no-cov tests/test_anywhere.py -k 'affordable_options_order or compact_list_and_matching_detail' --tb=short
E   assert [3, 0, 1, 2, 4] == [2, 4, 1, 3, 0]
FAILED tests/test_anywhere.py::test_compact_list_and_matching_detail - assert...
FAILED tests/test_anywhere.py::test_affordable_options_order[mixed-report] - ...
FAILED tests/test_anywhere.py::test_affordable_options_order[mixed-estimate]
3 failed, 2 passed, 10 deselected in 14.22s

$ npm test -- tests/anywhere-route.test.ts
FAIL  tests/anywhere-route.test.ts > rejects the old closest-first list as an incomplete estimate
AssertionError: expected 200 to be 502 // Object.is equality
Test Files  1 failed (1)
     Tests  3 failed | 19 passed (22)
```

The backend test command used `ENVIRONMENT=ci`, the fixture provider and deliberately unused local endpoints for unit-test settings. An initial run without CI settings failed three readiness tests with missing `ENVIRONMENT` and `DATABASE_URL`. The configured rerun passed.

```text
$ uv sync --frozen
Installed 73 packages in 15.03s
$ npm ci --no-audit --no-fund
added 377 packages in 6m
$ .\.venv\Scripts\ruff.exe check .
All checks passed!
$ .\.venv\Scripts\ruff.exe format --check .
59 files already formatted
$ .\.venv\Scripts\mypy.exe --strict .
Success: no issues found in 59 source files
$ .\.venv\Scripts\pytest.exe -q --no-cov -m 'not integration and not stack' --tb=short
213 passed, 101 deselected, 15 warnings in 25.43s
$ npm run lint -- --max-warnings=0
✔ No ESLint warnings or errors
$ npm run typecheck
> tsc --noEmit
$ npm test
Test Files  15 passed (15)
     Tests  149 passed (149)
$ npm run e2e -- --list e2e/budget.spec.ts --grep 'opens five destination ideas|overage on every card'
Total: 4 tests in 1 file
$ python -X utf8 scripts/check_diff_hygiene.py origin/main
Diff hygiene: no violations.
```

`node --check frontend/e2e/budget-api-stub.mjs` and `git diff --check origin/main...HEAD` each exited 0 without output. The diff hygiene script needed explicit UTF-8 mode on Windows.

Not run locally are database-backed integration tests, the backend coverage gate, Compose and image jobs, the production build and client-bundle check, and Playwright execution. The hosted workflow provides isolated services and the signed-in browser fixture. Local work made no paid or live provider calls.

## Quality rules self-check

Q1–Q16 checked against the approved spec and displayed evidence. No exceptions.

## New dependencies

None.

## Deviations from the spec

None.

## Risks and known limits

Claude QA should confirm the signed detail request still uses the card's provider index and verify keyboard order, axe, and both narrow layouts on the draft PR head. The API and web validator need to ship together.

## Follow-ups

None.
