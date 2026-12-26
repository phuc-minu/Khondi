# T0037 · Five city options for a country · Codex → Claude handoff

| Field | Value |
| --- | --- |
| Task | T0037-country-city-options |
| Step | 3 · Implementation handoff |
| Author | Codex (senior developer) |
| For | Claude (code review and QA) |
| Date (UTC) | 2026-12-26 15:26 |
| Branch | `codex/T0037-country-api` |
| Implementation commit | `a4497c639082bb4a5cd627dfb1f13f4cf128d6c1` |
| PR | [#150 (draft)](https://github.com/phuc-minu/Khondi/pull/150) |
| State | `needs-claude-review` |

## What changed

- [Anywhere report route](../../../backend/khondi_api/estimates/anywhere_routes.py) selects the country list prompt when the validated trip has a destination. It rejects the country name as a city using the same normalization as duplicate detection. The existing output-validation retry path handles that rejection.
- [Anywhere provider](../../../backend/khondi_api/estimates/anywhere_provider.py) defines `country-list-v1` on the existing compact schema and retry policy. The list uses the destination as JSON data. The breakdown receives the country from the signed trip as a separate JSON field.
- [API integration tests](../../../backend/tests/test_anywhere_api.py) and [provider tests](../../../backend/tests/test_anywhere.py) cover the country path, blank and named request compatibility, and existing failure and spend rules. The token format and API response contracts retain their existing shapes.

## Acceptance criteria

| # | Criterion | State | Evidence |
| --- | --- | --- | --- |
| 1 | Destination table and routing | Part B | Web recognition and routing are in Part B. |
| 2 | Five distinct affordable-first options, one daily search, matching breakdowns | Done | Fake-provider API test checks five Spanish cities, original indexes, matching totals and categories, and one daily count after opening all five. |
| 3 | Keep all five when over budget | Done | Country replay checks every card has a negative difference equal to its overage and stays in total-price order. |
| 4 | Blank and named provider requests stay the same | Done | Test fixes the trip dates and compares the raw SDK body digests to the base commit for the blank list, blank breakdown, and named estimate, including instructions and schema. |
| 5 | Questions preserve trip state and make zero calls | Part B | Web interaction. |
| 6 | Invalid and timed-out lists yield no cards and show the error | Partial | API tests check country-name echo, too few cities, duplicates, malformed output, timeout and retry cutoff. The error wording and actions are in Part B. |
| 7 | Breakdown gets the country and refuses altered reports without calling the provider | Done | Tests check the country in all detail attempts and a 410 for an altered token with no provider call or claim. Existing signing tests cover lifetime and size. |
| 8 | Destination instructions travel as data | Done | Fake transport inspects list, breakdown and named estimate messages. Role-like content remains in the JSON value of one user message. |
| 9 | Worst-case cost and private logs | Done | Two list and ten detail attempts at the token ceilings settle exactly 17,020 microdollars. Tests inspect application logs for the absence of the country, city names and injected text. |
| 10 | Typo false positives | Part B | Web recognition. |
| 11 | Keyboard, accessibility and layouts | Part B | Web QA. |
| 12 | Lint, type checks, coverage and all CI jobs | Partial | Local lint, types and suites passed. GitHub Actions and Claude QA track the final draft head separately. |
| 13 | Live city and timing run | Not done | The approved run belongs to Claude after both PRs merge. |

## Commands run and real output

Backend checks ran on Linux CPython 3.12.10 with the frozen lockfile, test-owned PostgreSQL 16 and Redis 7.4 containers, and a fake provider transport. The full suite includes the database-backed tests. The first local setup exposed missing contract-fixture files and a localhost service mismatch for the readiness test. The rerun mounted the existing fixture directory and gave the readiness test both services at the expected ports inside the isolated container namespace.

```text
$ uv sync --frozen --no-install-project
Installed 71 packages in 667ms

$ ruff check .
All checks passed!
$ ruff format --check .
59 files already formatted
$ mypy --strict .
Success: no issues found in 59 source files

$ python -m pytest -q --cov --cov-fail-under=85 --tb=short --show-capture=no --disable-warnings
Required test coverage of 85% reached. Total coverage: 95.59%
317 passed, 9 deselected, 30 warnings in 74.36s (0:01:14)
```

The body comparison test also ran against the application at base commit `0dcf7d9`.

```text
$ python -m pytest -q --no-cov --disable-warnings tests/test_anywhere_api.py::test_blank_and_named_provider_requests_match_base
1 passed, 11 warnings in 3.99s
```

Three isolated copies each changed one rule. Each command exited 1. The passing suite ran with the implementation restored.

```text
$ python -m pytest -q --no-cov --disable-warnings --tb=short 'tests/test_anywhere_api.py::test_list_failure_is_bounded[United States-country_name]'
E    +    where json = <Response [200 OK]>.json
FAILED tests/test_anywhere_api.py::test_list_failure_is_bounded[United States-country_name]
1 failed, 11 warnings in 3.82s

$ python -m pytest -q --no-cov --disable-warnings --tb=short --show-capture=no 'tests/test_anywhere_api.py::test_luna_reserves_each_of_twelve_attempts[country]'
E     At index 0 diff: None != 'Spain'
FAILED tests/test_anywhere_api.py::test_luna_reserves_each_of_twelve_attempts[country]
1 failed, 11 warnings in 4.60s

$ python -m pytest -q --no-cov --disable-warnings --tb=short --show-capture=no tests/test_anywhere_api.py::test_blank_and_named_provider_requests_match_base
E     At index 0 diff: '6802e8d7b4a4c0c3c8ebf6cc9577cf4528d044f011b219128d5903cb1068b77d' != 'bac14e76aa6454c34fecd841f5716cdb82692f8252814769ef9461f93d3b08c8'
FAILED tests/test_anywhere_api.py::test_blank_and_named_provider_requests_match_base
1 failed, 11 warnings in 4.05s
```

```text
$ ruff check scripts
All checks passed!
$ ruff format --check scripts
4 files already formatted
$ mypy --strict scripts
Success: no issues found in 4 source files
$ pytest -q scripts/tests
55 passed in 0.06s

$ npm ci
added 384 packages, and audited 385 packages in 13s
$ npm run lint -- --max-warnings=0
✔ No ESLint warnings or errors
$ npm run typecheck
> tsc --noEmit
$ npm test
Test Files  15 passed (15)
     Tests  149 passed (149)
```

### Checks not run locally

- Compose stack and image smoke jobs, Playwright, and secret scan. The PR uses the existing GitHub Actions workflow for those checks. The backend and secret-scan jobs passed on the implementation commit. [Implementation run](https://github.com/phuc-minu/Khondi/actions/runs/51967801816).
- The country-recognition matrix, error copy, and accessibility scenarios belong to Part B.
- No live provider calls or paid city and timing checks. The handoff awaits independent Claude review and QA.

## Quality rules self-check

- Q1–Q5 · Part A only. The production diff stays in two API modules and uses the existing report contract and attempt flow.
- Q6–Q9 · Typed provider output and narrow validation use the existing failure handling. Request-boundary tests and mutations cover changed behavior.
- Q10–Q13 · Evidence is recorded above. The implementation reuses the provider schema, retry rules, name normalization and signing.
- Q14–Q16 · Structured logs record the prompt version. Log tests cover private values. The quality gates and configuration files are untouched.
- Exceptions · None.

## New dependencies

None.

## Deviations from the spec

None.

## Risks and known limits

The prompt sets the geographic constraint. The API can reject the normalized country name but cannot verify the geography of every returned city. The existing worldwide fixture has no country list, so a country request in that fixture mode returns the normal incomplete-list error. The tests replay successful country lists through a fake OpenAI transport.

## Follow-ups

Part B will add web recognition, country results and error wording. After both parts merge, Claude owns the approved live check of city suitability and response time.
