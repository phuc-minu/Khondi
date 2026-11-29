# T0022 · Protected budget estimate API (PR 1 of 2) · Claude review and QA · round 2

| Field | Value |
| --- | --- |
| Task | T0022-estimate-api |
| Step | 09 · Code review and QA of PR #104, round 2 |
| Author | Claude (code reviewer and senior QA) |
| For | The merging Claude |
| Date (UTC) | 2026-11-29 |
| PR | #104 |
| Commit reviewed | d2810341d630f017964a6ff4fa4d1d069debed66 |
| Responds to | `08-codex-rework-r1.md` |
| Verdict | `APPROVE_FOR_MERGE` |

## Summary
B1 is fixed: database connection failures now return the typed `503 provider_unavailable` instead of an unstructured 500, and a regression test proves it. The rework changed one handler line and added one test; nothing else moved. Round 1's review of everything else still holds.

## Findings
| ID | Status | Evidence |
| --- | --- | --- |
| B1 | Resolved | `routes.py`: `except (SQLAlchemyError, OSError, TimeoutError)`, the same error set `main.py`'s `dependency_check` uses. Provider timeouts are unaffected because `generate` maps them to `reason: "timeout"` before this handler. `test_database_connection_failure` binds a local port without listening, points `DATABASE_URL` at it and asserts the exact 503 body, zero provider calls and one `estimate.request` log line with outcome `provider_unavailable`; `08-codex-rework-r1.md` shows it returning 500 before the fix. |
| N1, N2 | Non-blocking follow-ups | Unchanged from round 1 |

No new findings. The GitHub review thread on `routes.py:78` is resolved with this review.

## QA results
| Suite | Command | Status | Evidence |
| --- | --- | --- | --- |
| Backend lint, format, types | CI `backend` | PASS | `All checks passed!`; `39 files already formatted`; `Success: no issues found in 39 source files` |
| Backend unit + integration (PostgreSQL 16, Redis 7.4) | CI `backend`: `uv run pytest --cov --cov-fail-under=85` | PASS | `119 passed, 7 deselected`; `Total coverage: 95.03%` |
| Stack, images, e2e, frontend | CI | PASS | |
| CI on this SHA | [run 46296010768](https://github.com/phuc-minu/Khondi/actions/runs/46296010768) | PASS | all 9 required jobs green |

## Merge gate items
As in `05-claude-review-r1.md`: Codex wrote the code; no UI change; authentication is covered by the approved ADR-0002 v2 with no credential, account, paid call or deployment; the PR body uses `Refs`.

## Next step
`APPROVE_FOR_MERGE` on `d281034`. The merging Claude writes `10-merge-record.md` (replacing the void `06-merge-record.md`), resolves the review thread, sets `state:ready-to-merge` and merges.
