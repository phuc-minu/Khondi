# T0022 · Estimate spend reservation · Codex → Claude handoff

| Field | Value |
| --- | --- |
| Task | T0022-estimate-api |
| Step | 4 · Spend-control implementation handoff |
| Author | Codex (senior developer) |
| For | Claude (code review and QA) |
| Date (UTC) | 2026-11-29 |
| Branch | `codex/T0022-estimate-spend` |
| Implementation commit | `0609bf4bb90dd6ae18a41e248a5e0279e4b7b837` |
| PR | [#105](https://github.com/phuc-minu/Khondi/pull/105) (draft, depends on [#104](https://github.com/phuc-minu/Khondi/pull/104)) |
| State | `needs-claude-review` |

## What changed

- `estimates/limits.py` releases expired reservations, atomically admits within the monthly ceiling, and settles the reservation against actual usage. Admission and settlement acquire the same month-row lock before touching reservations.
- `estimates/routes.py`, `service.py` and `attempt.py` reserve before calling the provider and settle in a `finally` block. The ledger uses integer microdollars. Maximum liability and actual usage are rounded upward and the cap is rounded downward.
- `settings.py`, Compose and `.env.example` expose the approved spend settings. The fixture returns a typed unavailable result if its recorded usage would exceed the configured token ceilings.
- `tests/test_estimate_api.py` covers concurrent admission, expired reservations, actual spend and release on retries and provider errors, and the undersized-ceiling case. The first draft already contains the Alembic revision.

## Acceptance criteria

| # | Criterion | Result | Evidence |
| --- | --- | --- | --- |
| 6 | Atomic cap, excess requests denied before provider calls, expiry and settlement | Implemented | `test_monthly_cap_and_expired_reservations`, `test_fixture_respects_configured_token_ceiling` |
| 7–8 | Account for usage and log aggregate tokens and cost across attempts | Implemented | `test_provider_result_and_settlement` |
| 9 | Backend, migration and stack verification | See output | Full backend suite includes `test_estimate_migration_roundtrip` |

## Commands run and real output

```text
$ uv sync --frozen
Prepared 1 package in 670ms
Uninstalled 1 package in 0.47ms
Installed 1 package in 0.60ms

$ uv run ruff check .
All checks passed!

$ uv run ruff format --check .
39 files already formatted

$ uv run mypy --strict .
Success: no issues found in 39 source files

$ uv run pytest --cov --cov-fail-under=85 --tb=short
collected 127 items / 7 deselected / 120 selected
Required test coverage of 85% reached. Total coverage: 94.77%
=============== 120 passed, 7 deselected, 28 warnings in 30.44s ================

$ PYTHONUTF8=1 python scripts/check_diff_hygiene.py origin/codex/T0021-estimate-provider
Diff hygiene: no violations.
```

The backend suite ran in Linux with PostgreSQL 16 on port 5432 and Redis 7.4 on port 6379. Its migration test downgraded to `0001_baseline` and upgraded to `0002_estimate_limits`. The local Compose suite was not run because the isolated image build did not finish its runtime ownership steps. The hosted stack job provides that verification on the draft head.

## Quality rules self-check

- Q1–Q5 and Q11–Q13. This is the spend-control follow-up allowed by the spec's line-count split. It uses the existing migration, database engine factory and estimate provider port. No dependency changes.
- Q6–Q8. PostgreSQL transactions keep the ledger update and reservation record atomic. The request path reports cap and provider errors with typed codes. Token costs use Decimal before conversion to integer microdollars.
- Q9–Q10. Regression cases exercise the HTTP endpoint against PostgreSQL. During the first Windows run the concurrent test's short fixed wait elapsed with one rejection still in progress. The revised test waits for four denials while the two admitted calls are held at the provider.
- Q14–Q16. Cost and aggregate tokens are emitted through the existing structured request telemetry. No trip data, raw subject or token is added to logs. CI checks and gate settings are unchanged.

## New dependencies

None. See [the first handoff](03-codex-handoff.md) for the JWT and Windows zone database dependencies.

## Deviations from the spec

The split is recorded in [the first handoff](03-codex-handoff.md). The stale reservation and usage cleanup run in the request path as the spec requires.

## Risks and known limits

A future paid adapter must enforce the configured token ceilings before it incurs charges and report usage on every result where available. The fixture enforces the ceilings for its recorded usage. T0025 owns the paid adapter. Independent Claude review and QA still apply to both drafts.

## Follow-ups

Retarget and rebase the drafts in merge order under the stacked PR policy. No vendor adapter or Clerk environment is needed for the backend and migration tests.
