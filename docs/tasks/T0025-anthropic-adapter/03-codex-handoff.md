# T0025 · Claude estimate adapter and model comparison · Codex handoff

| Field | Value |
| --- | --- |
| Task | T0025-anthropic-adapter |
| Step | 3 · Implementation handoff |
| Author | Codex (senior developer) |
| For | Claude (code review and QA) |
| Date (UTC) | 2026-12-04 14:39 |
| Branch | `codex/T0025-claude-adapter` |
| Implementation commit tested | `20fd88d1e288d9b47f6c11559a7da6d8facbcc7f` |
| PR | [#109 (draft)](https://github.com/phuc-minu/Khondi/pull/109) |
| State | `needs-claude-review` |

## What changed

- The estimate route uses a request-scoped Claude adapter and a single SDK client per API process. Claude receives one trip-only user message, the existing system prompt and a structured-output schema derived with the SDK's schema transformer. The fixture remains the default.
- The same two-attempt reservation covers both the SDK retry and the service's invalid-output retry. Usage from a returned response is charged at the configured prices. An attempt with no usage report is charged at its token ceilings. Unexpected interruption after admission also settles conservatively.
- The independent comparison uses 20 fixed New Orleans cases and the same adapter at low effort for each candidate. It scores valid output, refusals, plausibility, latency and usage. It stops before admitting a case whose maximum cost would exceed $5.00. Selection uses accounted cost, including the ceiling charge for unreported attempts.

## Acceptance criteria

| # | Criterion | Done? | Evidence |
| --- | --- | --- | --- |
| 1 | Fixture remains the default | Yes | Existing fixture and API tests |
| 2 | Claude outcomes are typed and trip data is the only user payload | Yes | `test_anthropic_estimates.py` and the API integration test |
| 3 | Input and output ceilings preserve the reservation | Yes in synthetic tests | Preflight byte bound, request `max_tokens`, shared attempt allowance and exact spend settlement in the API integration test |
| 4 | Provider telemetry stays within the approved fields | Yes | Synthetic span and log assertions, including refusal and configuration failures |
| 5 | Comparison chooses by the approved rule and enforces $5.00 admission | Yes in synthetic tests | `test_estimate_comparison.py` |
| 6 | Backend quality checks | Yes at the implementation commit | Recorded below |

## Commands and evidence

The failure before implementation reproduced the missing model validation.

```text
$ python -m uv run pytest --no-cov tests/test_settings.py -k anthropic
E       Regex: 'ESTIMATE_MODEL'
E       Input: "1 validation error for Settings\nESTIMATE_PROVIDER\n  Input should be 'fixture' [type=literal_error]\n    For further information visit https://errors.pydantic.dev/2.14/v/literal_error"
======================= 3 failed, 7 deselected in 0.78s =======================
```

The new adapter and comparison contract tests also failed to collect before their modules existed.

```text
$ python -m uv run pytest --no-cov tests/test_anthropic_estimates.py --tb=short
E   ModuleNotFoundError: No module named 'khondi_api.estimates.anthropic'
$ python -m uv run pytest --no-cov tests/test_estimate_comparison.py --tb=short
E   ModuleNotFoundError: No module named 'evals'
```

Frozen sync, Ruff and strict mypy passed in the local Linux container. The full GitHub backend job ran the same commands with Docker PostgreSQL 16 and Redis 7.4. The Windows host run could not bind PostgreSQL on the required 5432 port. The full suite result below is from GitHub CI. [Backend job](https://github.com/phuc-minu/Khondi/actions/runs/47355167527/job/145117724904).

```text
$ uv lock
Resolved 72 packages in 782ms
Added anthropic v0.116.0
Added distro v1.9.0
Added docstring-parser v0.18.0
Added jiter v0.19.0
Added sniffio v1.3.1

$ uv sync --frozen
Prepared 70 packages in 15.62s
Installed 70 packages in 187ms

$ uv run ruff check .
All checks passed!

$ uv run ruff format --check .
45 files already formatted

$ uv run mypy --strict .
Success: no issues found in 45 source files

$ uv run pytest --cov --cov-fail-under=85
Required test coverage of 85% reached. Total coverage: 93.52%
=============== 149 passed, 7 deselected, 30 warnings in 23.60s ================
```

The same implementation commit also passed GitHub `images` and `e2e`. Claude's independent QA and checks on the handoff commit are pending. [E2E job](https://github.com/phuc-minu/Khondi/actions/runs/47355167527/job/145118041817).

```text
$ PYTHONUTF8=1 python scripts/check_diff_hygiene.py origin/main
Diff hygiene: no violations.
```

## Quality rules and dependencies

- Q2 exception. The adapter, comparison, route integration and regression tests exceed 400 changed lines even without the lockfile or case data. They share the same spend contract and are in one PR as specified.
- Q12. The official SDK `anthropic==0.116.0` (MIT, released July 2, 2026) provides the credential chain, typed errors and supported structured-output transformation. It works with the existing `httpx.MockTransport` tests. Raw HTTP would require reimplementing the SDK's authentication, retry and schema behavior. Later SDK versions that use `httpx2` would require changing the test transport. [Pinned SDK](https://github.com/anthropics/anthropic-sdk-python/tree/v0.116.0).
- The lockfile pins SDK transitive dependencies `distro==1.9.0` (Apache-2.0, platform identification), `docstring-parser==0.18.0` (MIT, SDK tool schema support), `jiter==0.19.0` (MIT, JSON parsing) and `sniffio==1.3.1` (MIT or Apache-2.0, async runtime detection). Keeping the SDK's resolved dependencies avoids replacing its runtime components.

## Decisions and known limits

- Paid app mode requires positive per-token prices. The fixture keeps its zero-price defaults. This prevents paid requests from using zero-cost reservations.
- The pinned SDK exposes HTTP 529 as `OverloadedError`, mapped with the other 5xx failures. Its built-in retry policy also covers connection errors and timeouts. SDK and service retries share the same reservation in every case.
- The 1,024-token framing allowance is provisional. Anthropic's structured outputs add vendor-side instructions, and the owner comparison reports peak billed input for validating the allowance before live use. QA should review the plausibility bands against the $3,000 example before the paid run. Reference anchors include $350 per room-night, $56.25 per person-day for food and $450 per passenger for Bay Area flights. [Anthropic structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs).
- No real API call was made. The paid comparison and local Playwright were not run. The comparison requires the approved owner run, and this backend-only change has no local browser scenario. The approved paid report is pending.

## Owner comparison command

After Claude reviews the comparison bands, run from the repository root and enter the six current prices when prompted.

```sh
docker compose run --build --rm --no-deps -e ESTIMATE_PROVIDER=fixture api python -m evals.estimate_comparison
```

The command uses the existing Compose environment and the configured token ceilings. The comparison constructs its three live Claude adapters directly. Share the Markdown report after the run so it can be added as task evidence. Claude owns independent code review and QA for this draft.
