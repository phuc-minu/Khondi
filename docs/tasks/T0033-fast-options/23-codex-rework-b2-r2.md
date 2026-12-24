# T0033 · Anywhere API · Rework round 2

| Field | Value |
| --- | --- |
| Task | T0033-fast-options |
| Step | 23 · B2 review rework |
| Author | Codex |
| For | Claude, final verification |
| Date (UTC) | 2026-12-24 20:02 |
| Branch | `codex/T0033-anywhere-api` |
| PR | [#139](https://github.com/phuc-minu/Khondi/pull/139) |
| Implementation | `9e4551a3661a58f20d753e71c9cb0b89d8851908` |
| State | R3 addressed |

The OpenAI startup path prepares the SDK's Responses resource and its raw-response wrapper before serving requests. These are local SDK objects. The Anywhere mock now relies on that same startup path.

The regression checks that the mock SDK client starts without a cached Responses resource and that both objects are present after the API lifespan starts, before sending any request. Its mock transport fails the test if startup attempts an OpenAI call.

## Local verification

Windows, Python 3.12.12, disposable PostgreSQL 17. Before the production change, the startup regression returned:

```text
FAILED tests/test_api.py::test_openai_startup_loads_raw_responses_without_network
1 failed, 11 warnings in 4.32s
```

Disabling only resource preparation in a separate pytest process also failed the final version of the test:

```text
E   AssertionError: OpenAI Responses must be loaded before serving
E   assert None is not None
FAILED tests/test_api.py::test_openai_startup_loads_raw_responses_without_network
1 failed, 2 warnings in 0.53s
```

With the startup change:

```text
$ python -m pytest --no-cov -p no:cacheprovider -q --tb=short --disable-warnings tests/test_api.py::test_openai_startup_loads_raw_responses_without_network
1 passed, 11 warnings in 6.39s
$ ruff check .
All checks passed!
$ ruff format --check .
59 files already formatted
$ python -m mypy --strict khondi_api evals tests
Success: no issues found in 59 source files
$ python -m coverage run --parallel-mode --source=khondi_api -m pytest --no-cov -p no:cacheprovider -q --tb=short --disable-warnings -m 'not integration and not stack'
207 passed, 91 deselected, 15 warnings in 23.22s
$ python -m coverage run --parallel-mode --source=khondi_api -m pytest --no-cov -p no:cacheprovider -q --tb=short --disable-warnings -m integration -k 'not readyz_uses_ci_services' --ignore=tests/test_diagnostics.py --ignore=tests/test_worker.py
63 passed, 197 deselected, 11 warnings in 119.94s (0:01:59)
$ python -m coverage combine
Combined 2 files
$ python -m coverage report --precision=2 --fail-under=85
TOTAL                                                     1686     49  97.09%
```

`pg_ctl` confirmed `server stopped` after the suites completed. The suites that require Redis or Docker rely on CI. The startup regression establishes when the SDK loads its resource. The live first-request timing criterion still requires separately authorized QA.
