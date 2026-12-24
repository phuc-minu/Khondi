# T0033 · Anywhere API · Rework round 1

| Field | Value |
| --- | --- |
| Task | T0033-fast-options |
| Step | 20 · B2 review rework |
| Author | Codex |
| For | Claude, review round 2 |
| Date (UTC) | 2026-12-24 19:48 |
| Branch | `codex/T0033-anywhere-api` |
| PR | [#139](https://github.com/phuc-minu/Khondi/pull/139) |
| Implementation | `6f7cc5bff0a01ba6c3c80041f335a81aa0292b14` |
| State | R1 and R2 addressed |

**R1.** Both Anywhere routes emit one `estimate.request` summary with the prompt version, configured model, outcome code, provider attempt count, input and output token counts, settled cost in microdollars, and total `latency_ms`. Each provider attempt still records `provider_ms` separately. The summary omits all request identifiers and trip data. Settlement updates the summary after its database transaction, including when request cancellation makes the charge fall back to the attempt ceiling. Authentication, validation, and claim refusals record zero provider attempts. The named route keeps its existing summary fields.

**R2.** Merged B1 head `d85238b1d5f1f802febd1cdac6142e565d72d94d` into B2 in `6ee12a3`. The two merge parents and result were:

```text
6ee12a3 42f4be36b92f67252e2f5c98704e6c88db0a994b d85238b1d5f1f802febd1cdac6142e565d72d94d Merge B1 review rework into the Anywhere API stack
```

## Local verification

Windows, Python 3.12.12, disposable PostgreSQL 17. The two focused logging tests failed against the previous implementation:

```text
E   AssertionError: assert [] == ['unauthentic...d_input', ...]
E   ValueError: not enough values to unpack (expected 1, got 0)
FAILED tests/test_anywhere_api.py::test_fixture_routes_reject_untrusted_state_and_replay
FAILED tests/test_anywhere_api.py::test_list_failure_is_bounded[timeout] - Va...
2 failed, 11 warnings in 9.84s
```

The Anywhere suite then passed with the new summaries, including the mixed reported and worst-case charge during cancellation:

```text
$ python -m pytest --no-cov -p no:cacheprovider -q --tb=short --disable-warnings tests/test_anywhere_api.py
15 passed, 11 warnings in 38.04s
```

The first parallel integration run returned `502` in the twelve-attempt test after the mock's first list attempt took `1903.2` ms and the request reached `2037` ms before it could retry. The summary correctly recorded one attempt and 200 microdollars. The mock SDK's lazy Responses resource now loads during test setup so this accounting test spends less of the production retry window on SDK initialization. The deadline, request assertions, and transport checks are unchanged.

Final lint and type checks used a disposable environment installed from the frozen lockfile.

```text
$ ruff check .
All checks passed!
$ ruff format --check .
59 files already formatted
$ python -m mypy --strict khondi_api evals tests
Success: no issues found in 59 source files
$ python -m coverage run --parallel-mode --source=khondi_api -m pytest --no-cov -p no:cacheprovider -q --tb=short --disable-warnings -m 'not integration and not stack'
206 passed, 91 deselected, 15 warnings in 33.19s
$ python -m coverage run --parallel-mode --source=khondi_api -m pytest --no-cov -p no:cacheprovider -q --tb=short --disable-warnings -m integration -k 'not readyz_uses_ci_services' --ignore=tests/test_diagnostics.py --ignore=tests/test_worker.py
63 passed, 196 deselected, 11 warnings in 123.01s (0:02:03)
$ python -m coverage combine
Combined 2 files
$ python -m coverage report --precision=2 --fail-under=85
TOTAL                                                     1682     49  97.09%
```

Docker and Redis remained unavailable locally. `pg_ctl` confirmed `server stopped` after the tests. All local provider traffic was handled by HTTPX mock transport or fixtures. Live timing and billed usage remain for separately authorized QA.
