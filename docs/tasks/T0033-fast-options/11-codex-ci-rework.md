# T0033 · Cancellation during settlement · 2026-12-24 UTC

Codex follow-up for [#134 backend CI](https://github.com/phuc-minu/Khondi/actions/runs/51617513473/job/159544945486) on 5015d6d. The cancelled Starlette request could interrupt the second await of the settlement task. Shield the cleanup from the enclosing AnyIO cancellation scope, propagate cancellation after settlement, and protect lease release and engine disposal. AnyIO 4.16.0 is already in the frozen environment through Starlette. No package changes.

## Regression evidence

Local PostgreSQL 17 on loopback, isolated disposable cluster. No provider calls. The original assertion failed before the change. The final test also checks for a leaked account lease.

```text
$ python -m uv run --frozen pytest -p no:cacheprovider -q --no-cov --tb=short tests/test_estimate_api.py::test_cancel_during_settlement
E   assert 0 == 250
1 failed, 11 warnings in 7.86s

$ python -m uv run --frozen pytest -p no:cacheprovider -q --no-cov --tb=short tests/test_estimate_api.py::test_cancel_during_settlement tests/test_estimate_api.py::test_monthly_cap_and_expired_reservations tests/test_estimate_accounting.py
26 passed, 11 warnings in 12.26s
$ python -m uv run --frozen ruff check .
All checks passed!
$ python -m uv run --frozen ruff format --check .
51 files already formatted
$ python -m uv run --frozen mypy --strict --cache-dir="$env:TEMP\khondi-t0032-mypy" khondi_api evals tests
Success: no issues found in 51 source files
```

Fresh CI and Claude review required for the updated code.
