# T0033 · Five usable destinations in under five seconds · Codex handoff

| Field | Value |
| --- | --- |
| Task | T0033-fast-options |
| Step | 33 · Speed fix implementation handoff |
| Author | Codex (Senior Developer) |
| For | Claude (code review and QA) |
| Date (UTC) | 2026-12-25 16:06 |
| Branch | `codex/T0033-speed-fix` |
| Commit tested | `e603a0d35b413c488128186cb84fcf3de01da340` |
| PR | [#145 (draft)](https://github.com/phuc-minu/Khondi/pull/145) |
| State | `needs-claude-review` |

## What changed

[Spec v3](31-spec-v3.md) and [Gate 1 approval](32-approval.md) cover the 4,700 ms list deadline and `anywhere-list-v2`. The provider adapter parses five compact options and converts each whole-dollar amount to cents before passing the existing `AnywhereList` to the route. Invalid replies and conversion errors retain reported usage. The existing report and detail contracts and the 6,000 ms web proxy limit continue to apply.

OpenAI documents `minItems`, `maxItems`, `minimum` and `maximum` for strict Structured Outputs on non-fine-tuned models. The generated list schema uses these bounds and requires every property of each object with `additionalProperties: false`. The local check uses the generated schema and a synthetic HTTP transport. Vendor acceptance awaits the approved live run. [OpenAI Structured Outputs](https://developers.openai.com/api/docs/guides/structured-outputs#supported-schemas)

## Acceptance criteria

| # | Status | Evidence |
| --- | --- | --- |
| 1 | Done | Controlled event-loop time returns five cards at 4,350 ms. A reply due at 4,701 ms returns 503 `provider_unavailable`, reason `timeout`, and settles the full 1,210 µ$ once. |
| 2 | Done | The list-to-detail replay checks six distinct amounts for each of five places in the signed detail input, category totals and breakdown items. Swapping Flights and Lodging in memory made the replay fail. |
| 3 | Done | The adapter reports `invalid_output` with known usage for every specified rejection and for booleans and numeric strings. The API returns its existing `estimate_incomplete` response without cards or a token and settles reported usage. |
| 4 | Done | The test runs maximum-size input through the existing byte bound and asserts the 4,600/1,500 list ceilings, 2,000 ms retry minimum and 17,020 µ$ maximum per report. |
| 5 | Partial | API contracts and web unit tests passed. The eight unchanged keyless Playwright cases passed on a separate local server. Signed-in cases await CI. |
| 6 | Partial | Ruff, strict mypy, the affected backend suites and frontend checks passed locally. The full backend run reached 94.72% and had one readiness test failure at the hard-coded default service ports. Full CI is delegated to the draft PR. |
| 7 | Pending | Claude will run the approved ten-case timing sample after merge. |

## Commands run and real output

The Python commands ran with 3.12.12 and the frozen lockfile. Database-backed regressions used new disposable PostgreSQL and Redis containers on loopback ports 45433 and 46380. The initial full suite also attempted the existing readiness test's read-only probes on its hard-coded ports 5432 and 6379 and got 503. The focused rerun used the disposable ports, and both disposable containers were removed. The local browser runner used port 45551. Its first run at the IP address served the sign-in-unavailable page with 200 instead of 503. The retry used the repository’s usual `localhost` hostname on the same isolated port.

```text
$ python -m pytest --no-cov -q --tb=short tests/test_anywhere.py tests/test_anywhere_api.py -k 'provider_list_schema or invalid_provider_lists or luna_reserves or list_api_deadline'
4 failed, 1 passed, 31 deselected, 11 warnings in 65.52s (0:01:05)
```

That run used the new tests before changing production. The old schema required `currency`, a valid compact reply returned `invalid_output`, the signed replay did not complete, and 4,350 ms returned the old 503 timeout. With the implementation, the same selection passed. Running just the signed replay with `anywhere_provider._USD_CATEGORIES` reordered in memory failed at the first matching detail with `E   assert 503 == 200`.

```text
$ python -m pytest -q --no-cov --tb=short --disable-warnings tests/test_anywhere.py tests/test_anywhere_api.py -k 'provider_list_schema or invalid_provider_lists or luna_reserves or list_api_deadline'
5 passed, 31 deselected, 11 warnings in 34.77s
$ python -m pytest -q --no-cov --tb=short --disable-warnings tests/test_anywhere.py tests/test_anywhere_api.py tests/test_budget_contract.py tests/test_report_state.py
43 passed, 11 warnings in 49.82s
$ python -m pytest -q --cov --cov-fail-under=85 --tb=short --disable-warnings
Required test coverage of 85% reached. Total coverage: 94.72%
FAILED tests/test_api.py::test_readyz_uses_ci_services - assert 503 == 200
1 failed, 300 passed, 9 deselected, 30 warnings in 275.26s (0:04:35)
$ ruff check .
All checks passed!
$ ruff format --check .
59 files already formatted
$ mypy --strict .
Success: no issues found in 59 source files
$ python -X utf8 scripts/check_diff_hygiene.py origin/main
Diff hygiene: no violations.
$ npm run lint -- --max-warnings=0
✔ No ESLint warnings or errors
$ npm run typecheck
> tsc --noEmit
$ npm test -- --maxWorkers=2
 Test Files  15 passed (15)
      Tests  147 passed (147)
$ npm run e2e -- --config .t0033-25c4b77d-playwright.config.ts --grep @keyless
  2 failed
  6 passed (1.1m)
$ npm run e2e -- --config .t0033-25c4b77d-playwright.config.ts --grep @keyless
  8 passed (7.2s)
```

## Quality rules self-check

Reviewed Q1–Q16. Exceptions are limited to local verification coverage described above. The production change is 54 added lines and 11 removed lines in the provider adapter.

## New dependencies

None.

## Deviations from the spec

None.

## Risks and known limits

Local tests use synthetic provider replies. Actual model schema acceptance and the 10-of-10 speed and price-quality result remain for the approved live run. Signed-in Playwright, Compose-stack checks, and full CI remain for the draft PR's CI and Claude QA.

## Follow-ups

Claude owns the post-merge run in [spec v3](31-spec-v3.md#repeat-timing-run-claude-after-merge).
