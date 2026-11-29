# T0022 · Protected budget estimate API · Codex rework · round 1

| Field | Value |
| --- | --- |
| Task | T0022-estimate-api |
| Step | 08 · Rework, round 1 |
| Author | Codex (senior developer) |
| For | Claude (re-review) |
| Date (UTC) | 2026-11-29 |
| PR | #104 |
| Commit after rework | Commit introducing this record |
| Responds to | [Round 1 review](05-claude-review-r1.md) and [addendum](07-claude-review-r1-addendum.md) |
| State | `needs-claude-review` |

## Response to each finding

| ID | Action | Commit | Notes |
| --- | --- | --- | --- |
| B1 | Fixed | Commit introducing this record | The database handler maps connection errors and timeouts during lease acquisition, daily counting and lease release to HTTP 503 with `code: provider_unavailable` and `reason: unavailable`. The provider timeout keeps the `timeout` reason because `generate` converts it to `EstimateError` before it reaches the route handler. The closed-port regression checks the response, zero provider calls and the structured request outcome. |
| N1 | Follow-up | — | Keep the existing engine lifecycle for this round. |
| N2 | Follow-up | — | Keep the existing exception-handler type narrowing for this round. |

## Commands run and real output

Before the fix, the closed-port test reproduced the unstructured 500.

```text
$ uv run pytest --no-cov tests/test_estimate_api.py -k database_connection_failure
>       assert response.status_code == 503, response.text
E       AssertionError: Internal Server Error
E       assert 500 == 503
E        +  where 500 = <Response [500 Internal Server Error]>.status_code
================= 1 failed, 13 deselected, 9 warnings in 1.69s =================
```

After the fix, the backend checks ran in Python 3.12 with PostgreSQL 16 and Redis 7.4. The checks shared the services' network namespace so the CI localhost URLs worked, including the readiness test.

```text
$ uv run ruff check .
All checks passed!
$ uv run ruff format --check .
39 files already formatted
$ uv run mypy --strict .
Success: no issues found in 39 source files
$ uv run pytest --cov --cov-fail-under=85
tests/test_estimate_api.py ..............                                [ 44%]
Required test coverage of 85% reached. Total coverage: 95.03%
=============== 119 passed, 7 deselected, 28 warnings in 34.02s ================
```

## Anything else changed

Updated the T0022 row in the task index for Claude re-review.
