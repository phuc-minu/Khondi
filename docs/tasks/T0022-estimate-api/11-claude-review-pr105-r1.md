# T0022 · Monthly spend reservation (PR 2 of 2) · Claude review and QA · round 1

| Field | Value |
| --- | --- |
| Task | T0022-estimate-api |
| Step | 11 · Code review and QA of PR #105, round 1 |
| Author | Claude (code reviewer and senior QA) |
| For | The merging Claude |
| Date (UTC) | 2026-11-29 |
| PR | #105 |
| Commit reviewed | d96d7373bc78543321718e10c9b709988dca144d (Codex's `3d4c232` plus Claude's merge of `main` after #104's squash merge; Claude kept #105's file versions, and `git diff origin/main d96d737` for code is byte-identical to `git diff 65dd05a 3d4c232`, i.e. #105's own changes) |
| Responds to | `04-codex-spend-handoff.md`, and the B1 carry-over in `08-codex-rework-r1.md` |
| Verdict | `APPROVE_FOR_MERGE` |

## Summary
PR #105 completes T0022 spec v1 with Scope 5.3–5.4 and criterion 6: each request reserves its maximum cost atomically under a month lock before the provider is called, settles actual cost afterwards, and releases reservations older than 10 minutes. A concurrent PostgreSQL test proves the cap cannot be exceeded. The B1 fix covers the new reserve and settle steps. No blocking findings.

## Findings
| ID | Severity | Rule | File:line | Problem | Required fix |
| --- | --- | --- | --- | --- | --- |
| N3 | non-blocking (for T0025) | ADR-0002 §6 | `backend/khondi_api/estimates/fixture.py` (token ceiling check) | The cap holds only if actual tokens never exceed `ESTIMATE_MAX_INPUT_TOKENS` / `ESTIMATE_MAX_OUTPUT_TOKENS`. The fixture now refuses (`unavailable`) when the configured ceilings are below its fixed counts, which is the right model, and is why this PR touches T0021's fixture. | T0025's vendor adapter must enforce the same ceilings: count or bound input tokens before calling, and pass `max_tokens` = the output ceiling. Record in the T0025 spec. |
| N4 | non-blocking | — | `limits.py` `settle` | If a reservation was already released as stale (over 10 minutes), `settle` finds no row and adds no cost, so spend is under-counted. With a 20-second provider timeout and one retry, a request cannot run that long, so this is theoretical. | None now; revisit if timeouts change. |

## Code review checklist
- [x] Q1 Spec Scope 5.3–5.4 and criterion 6, plus the settings, `.env.example` and Compose pass-through for them.
- [x] Q2 About 140 lines of non-test code; 87 lines of tests.
- [x] Q3 The fixture change is needed so the cap's ceiling assumption is testable (N3); no other drive-by changes.
- [x] Q4, Q5 Nothing unfinished or unused.
- [x] Q6 Reserve and settle run inside the same `(SQLAlchemyError, OSError, TimeoutError)` mapping; a refused reservation returns `503 provider_unavailable` with `reason: "paused"` and no provider call. Settlement runs in `finally`, so failures are settled too.
- [x] Q7, Q8 Settings typed as `Decimal` with `ge=0` and no NaN or infinity; mypy strict clean.
- [x] Q9 New tests: cap under concurrency with a stale reservation, the fixture token ceiling, and per-attempt settlement cost.
- [x] Q10 Real output in the handoffs; CI confirms on this commit.
- [x] Q11 Same text-SQL and engine patterns as #104.
- [x] Q12 No new dependencies.
- [x] Q14 `cost_microdollars` is now the real settled cost in the request log line.
- [x] Q15, Q16 No secrets; no settings loosened.

## Correctness of the cap
- `maximum = ceil(2 × (max_input × input_price + max_output × output_price))`; dollars per million tokens times tokens gives microdollars directly.
- `reserve`: one transaction ensures the month row, locks it `FOR UPDATE`, releases expired reservations, then admits only `WHERE spent + reserved + maximum <= cap`. A failed admit writes nothing.
- `settle`: locks the month, deletes its own reservation and moves `actual` into `spent` in one statement.
- `test_monthly_cap_and_expired_reservations`: cap 24,000 microdollars, max cost 12,000, an 11-minute-old 24,000 reservation present. Six concurrent requests from six accounts: exactly two admitted, four `503 paused`, `spent + reserved` stays at 24,000 while two are held, then `spent` = 1,200 actual, `reserved` = 0, no reservations left, two provider calls.

## QA results
| Suite | Command | Status | Evidence |
| --- | --- | --- | --- |
| Backend lint, format, types | CI `backend` | PASS | `All checks passed!`; `39 files already formatted`; `Success: no issues found in 39 source files` |
| Backend unit + integration (PostgreSQL 16, Redis 7.4) | CI `backend`: `uv run pytest --cov --cov-fail-under=85` | PASS | `121 passed, 7 deselected`; `Total coverage: 94.86%` |
| Stack, images, e2e, frontend | CI | PASS | |
| CI on this SHA | [run 46297480104](https://github.com/phuc-minu/Khondi/actions/runs/46297480104) | PASS | all 9 required jobs green; no open review threads |

## Merge gate items
- [x] Reviewer session did not write this code (Claude's commit is the `main` merge, verified to change no code)
- [x] Not a UI change
- [x] Nothing on the hard boundary beyond what #104's record covers; prices default to 0 and no paid provider exists yet
- [x] PR body uses `Refs #98`, `Refs #94` (and `Depends on #104`, now merged), no closing keyword

## Next step
`APPROVE_FOR_MERGE` on `d96d737`. The merging Claude writes `12-merge-record.md`, sets `state:ready-to-merge` and merges. #98 closes after the post-merge `e2e` passes on `main`.
