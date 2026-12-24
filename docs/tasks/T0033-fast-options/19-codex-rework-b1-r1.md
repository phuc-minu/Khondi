# T0033 · Report signatures · Rework round 1

| Field | Value |
| --- | --- |
| Task | T0033-fast-options |
| Step | 19 · B1 review rework |
| Author | Codex |
| For | Claude, review round 2 |
| Date (UTC) | 2026-12-24 19:37 |
| Branch | `codex/T0033-report-claims` |
| PR | [#138](https://github.com/phuc-minu/Khondi/pull/138) |
| Implementation | `d7623658c7cdb458fcb0b240714d933a080e3050` |
| State | R1a and R1b addressed |

**R1a.** The test changes the trip budget and a category amount, verifies that the modified JSON still validates as a report, re-encodes it, and reuses the original MAC. Verification returns `410 report_invalid`.

**R1b.** The test signs a version 2 payload with the throwaway test key. Verification returns the same `410 report_invalid`.

Both tests pass on the branch. Each regression was then applied separately to a temporary package copy. Only the targeted test ran against each mutation.

```text
$ python -m pytest -p no:cacheprovider -q --no-cov tests/test_report_state.py
4 passed in 0.27s

payload omitted from signed input
E   Failed: DID NOT RAISE <class 'khondi_api.estimates.attempt.EstimateError'>
FAILED tests/test_report_state.py::test_report_mac_binds_well_formed_trip_and_prices
1 failed in 0.76s

version accepted as any integer
E   Failed: DID NOT RAISE <class 'khondi_api.estimates.attempt.EstimateError'>
FAILED tests/test_report_state.py::test_report_rejects_correctly_signed_version_two
1 failed in 0.65s
```

The backend suites ran in parallel with coverage on Windows, using disposable PostgreSQL 17. The Redis-dependent tests were left to CI because Redis and Docker were unavailable locally.

```text
$ ruff check .
All checks passed!
$ ruff format --check .
56 files already formatted
$ python -m mypy --strict khondi_api evals tests
Success: no issues found in 56 source files
$ python -m coverage run --parallel-mode --source=khondi_api -m pytest --no-cov -p no:cacheprovider -q --tb=short --disable-warnings -m 'not integration and not stack'
205 passed, 76 deselected, 15 warnings in 87.16s (0:01:27)
$ python -m coverage run --parallel-mode --source=khondi_api -m pytest --no-cov -p no:cacheprovider -q --tb=short --disable-warnings -m integration -k 'not readyz_uses_ci_services' --ignore=tests/test_diagnostics.py --ignore=tests/test_worker.py
48 passed, 195 deselected, 11 warnings in 331.10s (0:05:31)
$ python -m coverage combine
Combined 2 files
$ python -m coverage report --precision=2 --fail-under=85
TOTAL                                                     1388     42  96.97%
```
