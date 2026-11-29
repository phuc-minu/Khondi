# T0022 · Protected budget estimate API (PR 1 of 2) · Claude review and QA · round 1

| Field | Value |
| --- | --- |
| Task | T0022-estimate-api |
| Step | 05 · Code review and QA of PR #104, round 1 (number 04 is the spend handoff on PR #105) |
| Author | Claude (code reviewer and senior QA) |
| For | The merging Claude |
| Date (UTC) | 2026-11-29 |
| PR | #104 |
| Commit reviewed | 9b5a1eaee85372a224d2e2dc1f26fde44fa45912 (Codex's `a528395` plus Claude's merge of `main` after T0021 merged; the merge changed only the T0022 index row) |
| Responds to | `03-codex-handoff.md` |
| Verdict | `APPROVE_FOR_MERGE` |

## Summary
PR #104 delivers spec v1 minus Scope 5.3–5.4 and criterion 6 (spend reservation), which Codex split into PR #105 as the spec allows when non-test code passes 400 lines. Auth runs before the body is read and fails closed; validation, the daily limit, the in-flight lease, cents math, retries and redacted telemetry all match the spec and are tested against real PostgreSQL. No blocking findings.

## Findings
| ID | Severity | Rule | File:line | Problem | Required fix |
| --- | --- | --- | --- | --- | --- |
| N1 | non-blocking | Q11 / efficiency | `backend/khondi_api/estimates/routes.py` (`make_engine` per request) | A new SQLAlchemy engine and pool is created and disposed on every request, adding connection setup to each estimate. Correct, but wasteful. | Follow-up: create one engine at startup (like the queue in `main.py`) and reuse it. Not needed for this PR. |
| N2 | non-blocking | Q6 | `routes.py` `estimate_error` | Uses `assert isinstance(...)` to narrow the handler's argument type; asserts vanish under `python -O`. The handler is only registered for `EstimateError`, so behaviour is unaffected. | Follow-up: narrow with an `if not isinstance(...): raise` instead. |

## Code review checklist
- [x] Q1 Spec v1 scope, with the allowed split (handoff records it); Scope 5.3–5.4 and criterion 6 are in PR #105.
- [x] Q2 About 400 lines of non-test code including the migration; 370 lines of tests.
- [x] Q3 Moving `fresh_database`, `admin` and `fetch_value` from `test_migrate.py` to `conftest.py` is needed for reuse; no test was weakened.
- [x] Q4, Q5 No stubs; the spend tables in the migration are used by PR #105, which is stacked on this one.
- [x] Q6 Specific exceptions only: `jwt.PyJWTError`, `ValidationError`, `TypeError`, `OverflowError` map to 401; `SQLAlchemyError` maps to 503; nothing swallowed into a fake answer. See N2.
- [x] Q7 Claims parsed into `SessionClaims`; body parsed with `EstimateRequest.model_validate_json` after auth; provider output already validated by T0021.
- [x] Q8 mypy strict clean.
- [x] Q9 Handoff shows the auth tests failing (404) before the route existed.
- [x] Q10 Real output in the handoff; CI confirms on this commit.
- [x] Q11 Shared logger, settings and migration patterns followed. See N1.
- [x] Q12 `PyJWT[crypto]==2.15.1` (MIT; adds `cryptography`, `cffi`, `pycparser`), chosen over `clerk-backend-api` for networkless verification with no HTTP client; `tzdata` only on Windows for local development, since the Linux image has zone data. Justified in the handoff.
- [x] Q13 Comments explain why (lease release, CI role grant).
- [x] Q14 One `estimate.request` line with id, outcome, model, prompt version, tokens, latency, cost and the HMAC account only when a key is set; tests assert no token, subject, trip field or body.
- [x] Q15 Tests generate RSA keys; no real Clerk key anywhere.
- [x] Q16 No CI or lint settings changed.

## Security review
- Only `RS256` is accepted (`algorithms=["RS256"]`), so `none` and HS256 key-confusion tokens fail (tested).
- `sub`, `sid`, `azp`, `exp`, `nbf` are required; `sts` other than `active` is rejected; `azp` must match a configured origin; 5 seconds of leeway.
- A single `Authorization` header with the `Bearer` scheme is required.
- Unconfigured auth returns 503 before anything else; unauthenticated requests never reach body parsing, the database or the provider (tested: provider calls 0, all four tables empty).
- Validation errors never echo submitted values (tested with sentinel strings).
- The in-flight release deletes only its own lease, so an expired request cannot free a newer one.

## QA results
| Suite | Command | Status | Evidence |
| --- | --- | --- | --- |
| Backend lint, format, types | CI `backend` | PASS | `All checks passed!`; `39 files already formatted`; `Success: no issues found in 39 source files` |
| Backend unit + integration (PostgreSQL 16, Redis 7.4) | CI `backend`: `uv run pytest --cov --cov-fail-under=85` | PASS | `118 passed, 7 deselected`; `Total coverage: 94.93%` |
| Migration upgrade/downgrade | `test_estimate_migration_roundtrip` in the run above | PASS | |
| Stack, images, e2e, frontend | CI | PASS | |
| CI on this SHA | [run 46294141327](https://github.com/phuc-minu/Khondi/actions/runs/46294141327) | PASS | all 9 required jobs green |

Claude ran no local backend commands because `uv` is not installed in the review environment; the CI run on the exact commit is the evidence.

## Merge gate items
- [x] Reviewer session did not write this code
- [x] Not a UI change
- [x] Hard boundary: this adds session verification (authentication), which ADR-0002 v2 covers and the Product Owner approved by merging #100 and instructing T0022 to start. No credential, Clerk account, paid call or deployment is involved; settings are empty in `.env.example` and the endpoint is disabled (503) until the owner supplies keys under O1.
- [x] PR body uses `Refs #98`, `Refs #94` (and `Depends on #103`, now merged), no closing keyword

## Acceptance criteria coverage (PR #104 part)
| # | Criterion | Verified how | Result |
| --- | --- | --- | --- |
| 1 | Every bad token → 401; unconfigured → 503; nothing written or called; bad body without token → 401 | `test_auth_precedes_body`, `test_rejected_requests_do_not_write_or_call_provider` | pass |
| 2 | Each invalid body → 422 with fields, no echo, no call | same test, 11 cases plus invalid JSON | pass |
| 3 | Fixture → 200, exact cents, total 300000, under/on/over | `test_fixture_totals_and_telemetry` | pass |
| 4 | 21st request → 429 daily with `resets_at`; 30-day prune | `test_daily_limit_and_retention` | pass |
| 5 | In-flight 429; stale lease taken over | `test_inflight_lock_and_takeover` | pass |
| 6 | Spend cap | PR #105 | split |
| 7 | Retry and error mapping | `test_provider_result` | pass |
| 8 | Log fields and redaction | `test_fixture_totals_and_telemetry` | pass |
| 9 | Checks and migration | CI run above | pass |

## Next step
`APPROVE_FOR_MERGE` on `9b5a1ea`. The merging Claude writes `06-merge-record.md`, sets `state:ready-to-merge` and merges. PR #105 is then retargeted to `main`, updated, reviewed and QA'd on its new head.
