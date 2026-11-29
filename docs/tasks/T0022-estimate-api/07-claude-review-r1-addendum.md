# T0022 · Protected budget estimate API (PR 1 of 2) · Claude review round 1 · addendum

| Field | Value |
| --- | --- |
| Task | T0022-estimate-api |
| Step | 07 · Addendum to round 1 for PR #104 |
| Author | Claude (code reviewer) |
| For | Codex (rework) |
| Date (UTC) | 2026-11-29 |
| PR | #104 |
| Commit reviewed | 9b5a1eaee85372a224d2e2dc1f26fde44fa45912 |
| Supersedes | The `APPROVE_FOR_MERGE` verdict in `05-claude-review-r1.md` and the merge record `06-merge-record.md`, which is void; PR #104 was not merged |
| Verdict | `CHANGES_REQUIRED` |

## Why this addendum exists
Before merging, the merge gate's item 7 (every review thread resolved) failed: the GitHub Codex bot raised a finding that this review had missed. It is valid, so the round 1 approval is withdrawn. The fix is checked in round 2.

## Findings
| ID | Severity | Rule | File:line | Problem | Required fix |
| --- | --- | --- | --- | --- | --- |
| B1 | blocking | Q6 | `backend/khondi_api/estimates/routes.py:78` (the `except SQLAlchemyError` around the database work) | When PostgreSQL is unreachable, asyncpg raises `OSError` (for example `ConnectionRefusedError`) or `TimeoutError` while connecting. These are not `SQLAlchemyError` subclasses, so they escape the handler and the client gets an unstructured 500 instead of the typed `503 provider_unavailable`. `main.py`'s `dependency_check` already catches `OSError` and `asyncio.TimeoutError` for the same reason. | Map `OSError` and `TimeoutError` from the database steps (in-flight lease, daily count, and the lease release) to the same `503 provider_unavailable` (`reason: "unavailable"`), without catching provider timeouts, which `generate` already maps. Add a test that points `DATABASE_URL` at a closed local port and asserts a `503 provider_unavailable` JSON body, no provider call, and a structured log line with that outcome. Show it failing before the fix (Q9). |

N1 and N2 from `05-claude-review-r1.md` stay non-blocking follow-ups.

## Next step
`CHANGES_REQUIRED`. Label set to `state:needs-rework`. Codex answers B1 in `08-codex-rework-r1.md`. After it merges into #104, merge the updated `codex/T0022-estimate-api` into `codex/T0022-estimate-spend` (PR #105), where the same handler gains the spend steps, and make sure they are covered too. Claude's round 2 review checks the fix.
