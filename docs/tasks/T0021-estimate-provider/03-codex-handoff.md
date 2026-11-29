# T0021 · Estimate provider port and fixture adapter · Codex → Claude handoff

| Field | Value |
| --- | --- |
| Task | T0021-estimate-provider |
| Step | 3 · Implementation handoff |
| Author | Codex (senior developer) |
| For | Claude (code review and QA) |
| Date (UTC) | 2026-11-29 |
| Branch | `codex/T0021-estimate-provider` |
| Implementation commit | `5d90c5d51cbbbb5776eb082c7998d7001d92aafd` |
| PR | [#103](https://github.com/phuc-minu/Khondi/pull/103) (draft) |
| State | `needs-claude-review` |

## What changed

- `schemas.py` defines the trip-only request and typed estimate and usage results.
- `provider.py` defines the async provider port and validates raw JSON responses.
- `prompt.py` defines the versioned system instructions, JSON user message, and structured output schema.
- `fixture.py` replays the New Orleans example and five failure scenarios, recording one span and one structured log per replay.
- `tests/test_estimate_provider.py` exercises the contract, prompt, replay, and telemetry.

## Acceptance criteria

| # | Criterion | Done? | Evidence |
| --- | --- | --- | --- |
| 1 | Estimate schema | Yes | `test_parse_valid_output`, `test_parse_rejects_schema_failures` |
| 2 | Trip input rules | Yes | `test_trip_and_prompt`, `test_invalid_trip` |
| 3 | Shared JSON parser | Yes | `test_parse_valid_output`, `test_parse_rejects_schema_failures` |
| 4 | Origin serialized as data | Yes | `test_trip_and_prompt` |
| 5 | Default and five failure responses | Yes | `test_fixture_result_and_telemetry` |
| 6 | Span and log fields | Yes | `test_fixture_result_and_telemetry` |
| 7 | Backend checks | Partial | Ruff, strict mypy and non-integration suite passed. Full suite needs CI services. |

## Commands run and real output

```text
$ uv sync --frozen --project backend
Prepared 61 packages in 27.02s
Installed 61 packages in 5.77s

$ uv run pytest --no-cov tests/test_estimate_provider.py
[Before implementation]
E   ModuleNotFoundError: No module named 'khondi_api.estimates'
============================== 1 error in 0.20s ===============================

$ uv run pytest --no-cov tests/test_estimate_provider.py
[After implementation]
============================= 33 passed in 0.13s ==============================

$ uv run ruff check .
All checks passed!

$ uv run ruff format --check .
32 files already formatted

$ uv run mypy --strict .
Success: no issues found in 32 source files

$ uv run pytest --cov --cov-fail-under=85
FAIL Required test coverage of 85% not reached. Total coverage: 79.01%
===== 2 failed, 83 passed, 7 deselected, 13 warnings, 20 errors in 20.37s =====

$ uv run pytest -m 'not integration and not stack'
Required test coverage of 85% reached. Total coverage: 94.15%
=============== 83 passed, 29 deselected, 13 warnings in 11.31s ===============

$ PYTHONUTF8=1 python scripts/check_diff_hygiene.py origin/main
Diff hygiene: no violations.
```

The full run failed in existing API readiness, worker, diagnostics and migration tests. The local Docker engine was unavailable, so the tests requiring PostgreSQL and Redis could not be verified. For the non-integration rerun, the connection unit test used test-only settings pointing to localhost and mocked both clients. The non-integration run reported 100% line coverage for the estimate package. The wheel build and archive listing verified that all three fixture response files are packaged.

## Quality rules self-check

- Q1–Q5, Q11–Q13: scoped modules, tests and task records. The diff exceeds the Q2 target when including the handoff and pasted test evidence.
- Q6–Q8: shared JSON validation, typed results, and explicit failure outcomes.
- Q9–Q10: public-contract tests, with pre-implementation failure and actual check output above.
- Q14–Q16: shared logging and tracing carry usage metadata only. No dependency, settings, or CI changes.

## New dependencies

None.

## Deviations from the spec

None in the implementation. Full backend verification is pending CI.

## Risks and known limits

The fixture replays sample amounts and fixed token counts. Transport failures have no result usage and report zero token counts and latency in telemetry. Claude should review the provider contract and telemetry and verify the full backend suite on the draft PR head.

## Follow-ups

T0022 consumes the port and owns HTTP integration and request-time date validation. T0025 owns the vendor adapter.
