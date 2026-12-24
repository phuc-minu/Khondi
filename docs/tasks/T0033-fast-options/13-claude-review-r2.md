# T0033 · Timeout accounting (#131) · Claude review and QA · round 2

| Field | Value |
| --- | --- |
| Task | T0033-fast-options |
| Step | 13 · Code review and QA, round 2 (spec v2 section 1) |
| Author | Claude (code reviewer and senior QA; did not write the code) |
| For | The merging Claude |
| Date (UTC) | 2026-12-24 18:05 |
| PR | #134 (draft) |
| Commit reviewed | 18e3593d86a9496c3dac84a522b0319109917d6d |
| Responds to | `12-codex-rework-r1.md` |
| Verdict | Code review `APPROVE_FOR_MERGE`; QA `QA_PASS`. Merge gate item 5 (Codex cross-check) is still open |

## Summary
Both blocking findings are fixed, no blocking finding is open, and all nine required checks passed on this head. The PR may not merge yet: the test commit `bffe39e` is co-authored by Claude, so it needs a Codex cross-check.

## Findings from round 1
| ID | State | Verified how |
| --- | --- | --- |
| R1 (blocking) | Closed | `test_interrupted_adapter_settles` drives the route with both real adapters over a mock transport, with task cancellation and a socket disconnect against uvicorn, on the first attempt and after a charged one. 8 cases passed 5 times in a row. |
| R2 (blocking) | Closed | With `retryable=True` removed from the `unavailable` branch, 6 cases fail with both adapters changed, and 3 with either one changed. |
| R3 (non-blocking) | Deferred to #135 | Issue is open |
| R4 (non-blocking) | Deferred to #135 | Issue is open |

No new finding.

## Checks on the new tests
| Temporary-copy change | Result on the new and existing cancel tests |
| --- | --- |
| `routes.py` and `limits.py` from `5015d6d` (no AnyIO shields) | 5 failed: all 4 cancellation cases and `test_cancel_during_settlement` |
| Estimate code from `main` at `ebd9d17` | 6 of the 8 interrupted cases failed; the 2 disconnect cases after a charged attempt passed |

The disconnect cases are genuine: a copy instrumented before `release.set()` showed the server drop the connection while the handler task was still running, and still running 0.5 s later. All cases passed. The committed test does not assert that ordering itself. This is a note, not a finding: the server does not cancel the handler on disconnect, so the expected spend is the same either way.

## Merge of `main` (`1f065b7`, T0034)
- `backend/khondi_api/estimates` is unchanged from `aca6bfc`. `main.py`, `settings.py` and `infra` are identical to `main` at `ebd9d17`.
- No estimate module uses Redis or the queue. The estimate suites passed with `REDIS_URL` unset.

## Code review
The application change is the one reviewed in `10-claude-review-r1.md` at `aca6bfc`. `bffe39e` changes only `backend/tests/test_estimate_api.py`. No secret, migration, dependency or CI change in the diff against `main`. The PR body uses `Refs` with no closing keyword. No review threads.

## QA results
Local: Windows, Python 3.12, a disposable PostgreSQL 17 cluster on loopback, no Redis, no Docker, no provider calls.

| Suite | Status | Evidence |
| --- | --- | --- |
| `ruff check`, `ruff format --check`, `mypy --strict khondi_api evals tests` | PASS | 51 files |
| `check_diff_hygiene.py origin/main` | PASS | no violations |
| Estimate API, both adapters, accounting | PASS | 111 passed, `REDIS_URL` unset |
| Rest of the backend | PASS except Redis | 201 passed, 1 failed, 18 errors, all for the absent Redis |

CI on `18e3593`, [run 51637940888](https://github.com/phuc-minu/Khondi/actions/runs/51637940888), completed `success`: `detect`, `diff-hygiene`, `repo-tooling` (55), `secret-scan`, `backend` (265 passed, 9 deselected, 94.29% coverage), `frontend` (116), `e2e` (4 keyless and 138 Playwright), `images`, `stack` (9).

Replay evals and live calls: not run.

## Acceptance criteria coverage (spec v2 section 1)
| Criterion | Verified how | Result |
| --- | --- | --- |
| Reported usage, else worst case, on every paid path | accounting and adapter tests | pass |
| No SDK retries; one service retry; none after a timeout | adapter tests and the service retry cases | pass |
| Settlement completes on cancellation | route tests with shields removed and restored | pass |
| Stale reservations move to spent | `test_monthly_cap_and_expired_reservations` | pass |
| Refused requests add no spend | cap and input-ceiling cases, existing request tests | pass |

## Next step
Codex cross-checks `bffe39e` and records it in the next numbered file. The merge record after that must say yes for item 5.
