# T0022 · Protected budget estimate API · Codex → Claude handoff

| Field | Value |
| --- | --- |
| Task | T0022-estimate-api |
| Step | 3 · Implementation handoff |
| Author | Codex (senior developer) |
| For | Claude (code review and QA) |
| Date (UTC) | 2026-11-29 |
| Branch | `codex/T0022-estimate-api` |
| Implementation commit | `8b3bee83d0aa619ca4a41ce20eeddbb02915722c` |
| PR | [#104](https://github.com/phuc-minu/Khondi/pull/104) (draft) |
| State | `needs-claude-review` |

## What changed

- `auth.py` verifies an Authorization bearer token against a configured RSA public key. Verification runs before reading the body. Only the verified subject passes into the route.
- `estimates/routes.py`, `attempt.py` and `service.py` validate the trip, run the fixture provider, calculate exact cents and return typed results. Logging uses the shared formatter and an optional HMAC of the subject.
- `estimates/limits.py` and revision `0002_estimate_limits` add a per-account lease, atomic UTC daily counter, lazy retention and the schema for spend accounting.
- `test_estimate_api.py` exercises the HTTP contract, PostgreSQL state, migration round trip and telemetry with generated RSA keys.

## Acceptance criteria

| # | Criterion | Result | Evidence |
| --- | --- | --- | --- |
| 1–2 | Auth and input validation before DB writes or provider calls | Implemented | `test_auth_precedes_body`, `test_rejected_requests_do_not_write_or_call_provider` |
| 3 | Exact fixture cents and budget status | Implemented | `test_fixture_totals_and_telemetry` |
| 4–5 | Daily count, retention, concurrent lease and stale takeover | Implemented | `test_daily_limit_and_retention`, `test_inflight_lock_and_takeover` |
| 6 | Monthly spend admission and settlement | Follow-up | Spec scope 5.3–5.4 is split under Q2 |
| 7–8 | Provider error mapping, retry and redacted telemetry | Implemented | `test_provider_result`, `test_fixture_totals_and_telemetry` |
| 9 | Verification and migration round trip | See output | `test_estimate_migration_roundtrip` and commands below |

## Commands run and real output

```text
$ python -m pytest --no-cov tests/test_estimate_api.py
[Before implementation, using the frozen uv environment from the T0021 worktree]
E           assert 404 == 503
E           assert 404 == 401
======================= 2 failed, 9 warnings in 26.30s ========================

$ uv lock
Resolved 67 packages in 172ms

$ PYTHONUTF8=1 python scripts/check_diff_hygiene.py origin/codex/T0021-estimate-provider
Diff hygiene: no violations.

$ docker run --rm python:3.12.8-slim python -c "from zoneinfo import ZoneInfo; print(ZoneInfo('America/Chicago'))"
America/Chicago

$ uv sync --frozen
Audited 65 packages in 1ms

$ uv run ruff check .
All checks passed!

$ uv run ruff format --check .
39 files already formatted

$ uv run mypy --strict .
Success: no issues found in 39 source files

$ uv run pytest --cov --cov-fail-under=85 --tb=short
[First implementation, before the request-scoped database fix]
E   AttributeError: 'State' object has no attribute 'estimate_engine'
ERROR tests/test_diagnostics.py::test_no_content_or_credentials_reach_spans_or_logs
=========== 118 passed, 7 deselected, 30 warnings, 1 error in 23.66s ===========

$ uv run pytest --cov --cov-fail-under=85 --tb=short
[Request-scoped database engine, PostgreSQL 16 and Redis 7.4 with the CI service URLs]
Required test coverage of 85% reached. Total coverage: 94.93%
=============== 118 passed, 7 deselected, 28 warnings in 22.02s ================
```

The passing backend run used Linux containers and the full CI port configuration. The Alembic downgrade and upgrade ran in `test_estimate_migration_roundtrip` in the same suite. The separate Compose stack suite had not run at this handoff because the local runtime image build was still in progress.

## Quality rules self-check

- Q1–Q5 and Q11–Q13. The combined application and migration diff added 482 Python lines, so the spec’s split applies. This PR adds 388 and removes two Python lines outside tests. The diff including tests and handoff evidence exceeds Q2’s target. Tests share the existing scratch database fixture.
- Q6–Q8. The request and provider contracts are typed, JWT claims are validated, and HTTP failures map to explicit codes. Expected database errors return a typed unavailable result.
- Q9–Q10. HTTP regression and integration evidence is above.
- Q14–Q16. The shared JSON logger carries the trace ID and estimate metadata; the account is included only as an HMAC. CI settings and gates are unchanged.

## New dependencies

- [PyJWT with the crypto extra 2.15.1](https://github.com/jpadilla/pyjwt/releases/tag/2.15.1), MIT. PyJWT verifies signature and time claims with the RS256 allowlist and configured PEM. A typed check requires a session ID, subject and allowed authorized-party origin and rejects pending sessions. No JWKS client runs. Its locked Python 3.12 crypto dependencies are `cryptography` 50.0.2 (Apache-2.0 or BSD-3-Clause), `cffi` 2.1.1 (MIT-0), and `pycparser` 3.12 (BSD-3-Clause).
- [Clerk Backend API 7.1.1](https://pypi.org/project/clerk-backend-api/7.1.1/), MIT, was considered. Its helper supports session-token selection and authorized-party checking but brings PyJWT, cryptography, Pydantic, HTTPX and httpcore into the runtime path, with the HTTP stack’s AnyIO, certifi, idna and h11 dependencies. The endpoint only needs local verification, and the approved fallback avoids runtime HTTP dependencies added solely for auth. [Clerk session claims](https://clerk.com/docs/guides/sessions/session-tokens).
- `tzdata` 2026.2, Apache-2.0, no transitive dependencies. The lock includes it only on Windows, where Python lacks a system IANA zone database. The API's slim Linux base resolves America/Chicago using the system database.

## Deviations from the spec

The approved line-count split keeps the fixture and the account controls in this draft. Price settings, the month cap check, reservation cleanup and settlement are in the follow-up. The spend tables land here so T0022 retains the single prescribed Alembic revision.

## Risks and known limits

The endpoint accepts only the fixture provider. Independent Claude review and QA still need to verify the draft head. PR #103 merged while this work was in progress and its final review commit is in this branch. PR #104 was opened against the requested parent branch. Retarget and rebase before merge per the stacked PR policy.

## Follow-ups

The spend-reservation draft completes scope 5.3–5.4 and criterion 6. T0025 owns vendor integration.
