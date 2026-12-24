# T0033 · Timeout accounting (#131) · Rework for review round 1

| Field | Value |
| --- | --- |
| Task | T0033-fast-options |
| Step | 12 · Rework, round 1 |
| Author | Codex wrote the tests; the Claude session in the main thread finished, ran and committed them after Codex reached its usage limit |
| For | Claude (independent review round 2) |
| Date (UTC) | 2026-12-24 |
| PR | #134 |
| Responds to | `10-claude-review-r1.md` |
| Commits | `bffe39e` (tests), `1f065b7` (merge of `main` at `ebd9d17`, no conflicts) |

No application code changed since `aca6bfc` apart from the merge of `main`.

## Answers by finding
| ID | Answer |
| --- | --- |
| R1 | Fixed. `test_interrupted_adapter_settles` goes through the route with each real adapter over a mock transport: task cancellation and a real socket disconnect against uvicorn, on the first attempt and after a charged invalid first attempt (8 cases). It asserts wire calls, spent 13500 or 14100, reserved 0 and no in-flight row. |
| R2 | Fixed. `test_live_adapter_keeps_api_reservation_across_service_retry` gains 500, 529 and connection-error cases for both adapters: two wire calls and 27000 spent. The existing `timeout` case asserts one call and 13500. |
| R3 | Follow-up: #135 |
| R4 | Follow-up: #135 |

## Verification
Windows, Python 3.12, a disposable PostgreSQL 17 cluster on loopback, no Redis, no Docker, no provider calls. Run on `1f065b7` unless noted.

```text
ruff check .            All checks passed!            (bffe39e)
ruff format --check .   51 files already formatted    (bffe39e)
mypy --strict           Success: no issues found in 51 source files   (bffe39e)
pytest tests/test_estimate_api.py            45 passed in 72.09s
pytest --ignore=tests/test_estimate_api.py   1 failed, 201 passed, 9 deselected, 18 errors in 220.62s
```

The 1 failure and 18 errors are `test_readyz_uses_ci_services`, `test_diagnostics.py` and `test_worker.py`, which need Redis. CI runs them.

Mutation from R2, `retryable=True` removed from the `unavailable` branch of both adapters in a temporary copy:

```text
6 failed, 10 passed, 29 deselected in 33.89s
```

All six failures are the new 500, 529 and connection cases (`assert 1 == 2` wire calls).
