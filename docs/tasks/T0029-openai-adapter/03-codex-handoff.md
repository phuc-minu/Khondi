# T0029 · OpenAI estimate adapter and cross-vendor comparison · Codex handoff

| Field | Value |
| --- | --- |
| Task | T0029-openai-adapter |
| Step | 3 · Implementation handoff |
| Author | Codex |
| For | Claude (code review and QA) |
| Date (UTC) | 2026-12-23 |
| Branch | `t3/openai-estimate-comparison` |
| Implementation commit tested | `6fdbc2ee0e46cbf6f3f882acf41d9ed06f39e40b` |
| PR | [Draft PR for this branch](https://github.com/phuc-minu/Khondi/pulls?q=is%3Apr+head%3At3%2Fopenai-estimate-comparison) |
| State | `needs-claude-review` |

## What changed

- `settings.py`, `main.py`, `routes.py` and Compose add the OpenAI provider option and one SDK client per API process. Each estimate gets its own two-attempt allowance. The fixture is still the default. Both paid providers require a model and positive token prices.
- `estimates/openai.py` uses the Responses API because all three candidate model pages list Responses and Structured Outputs, and OpenAI recommends Responses for new integrations. It sends the existing prompt and trip message with `text.format.strict=true` and the schema from `output_schema()`. The independent validator still checks the six categories and the amount and text constraints. The request disables response storage, selects the standard service tier and sends the configured output cap. [Responses API guide](https://developers.openai.com/api/docs/guides/migrate-to-responses) · [Structured Outputs guide](https://developers.openai.com/api/docs/guides/structured-outputs) · [Pricing](https://developers.openai.com/api/docs/pricing).
- SDK and invalid-output retries share one two-attempt allowance. A response without usage counts at the token ceilings, as does every unreported retry. As with Anthropic, the SDK also retries connection failures and timeouts within that same allowance. Provider spans and logs keep the existing six fields. The SDK request logger is restricted to warning level to protect trip data if SDK debug logging is configured.
- `estimate_comparison.py` scores the same 20 cases by vendor and model and lists any requested vendor skipped for missing credentials. The $5.00 cap covers all selected vendors in a run. Selection still requires 100% valid final outcomes, zero legitimate refusals and at least 95% plausibility, and uses the lowest accounted cost among qualifying candidates.

## OpenAI candidates for Claude review

Verified on 2026-12-23 UTC against the [OpenAI models page](https://developers.openai.com/api/docs/models). Claude reviews the candidates before the paid run.

| Tier | Exact model ID |
| --- | --- |
| Small and fast | [`gpt-6-luna`](https://developers.openai.com/api/docs/models/gpt-6-luna) |
| Mid | [`gpt-6.2-sol`](https://developers.openai.com/api/docs/models/gpt-6.2-sol) |
| Top | [`gpt-6.3-astra`](https://developers.openai.com/api/docs/models/gpt-6.3-astra) |

The adapter passes `ESTIMATE_EFFORT` for these three models and `gpt-6.1-terra`, whose pages document all three Khondi effort levels. It omits the request parameter for other IDs, so models such as `gpt-4.1-mini` receive their native defaults. The comparison uses low effort.

## Acceptance criteria

| # | Criterion | Evidence |
| --- | --- | --- |
| 1 | Fixture and Claude behavior | Existing backend tests and both variants of the API reservation integration test |
| 2 | OpenAI result and error mapping | Real SDK with synthetic `httpx.MockTransport` responses |
| 3 | Input and output bounds | Mock transport verifies the ceiling rejection, output cap, combined attempt limit and API spend settlement. OpenAI peak-usage validation follows the paid comparison. |
| 4 | Data and telemetry privacy | Request body, log and span assertions use private-text sentinels and synthetic credentials |
| 5 | Cross-vendor selection and $5.00 cap | Synthetic comparison tests exercise missing credentials and a cap that prevents admission of the next vendor |
| 6 | Quality gates | Local evidence below. Hosted CI and Playwright evidence follow on the draft PR. |

## Commands and evidence (Q10)

```text
$ python -m uv lock
Using CPython 3.12.12
Resolved 74 packages in 982ms
Added openai v2.54.0
Added tqdm v4.70.2

$ uv sync --frozen
Prepared 72 packages in 4.73s
Installed 72 packages in 244ms

$ python -m uv run ruff check .
All checks passed!

$ python -m uv run ruff format --check .
47 files already formatted

$ python -m uv run mypy --strict .
Success: no issues found in 47 source files

$ PYTHONUTF8=1 python scripts/check_diff_hygiene.py origin/main
Diff hygiene: no violations.
```

The first full Windows run published the test database and Redis on ephemeral ports. The existing readiness test uses the fixed CI ports.

```text
$ python -m uv run pytest --cov --cov-fail-under=85
FAILED tests/test_api.py::test_readyz_uses_ci_services - assert 503 == 200
==== 1 failed, 175 passed, 7 deselected, 30 warnings in 107.01s (0:01:47) =====
```

The final full run used a clean Linux copy with the tracked frontend contract fixtures, PostgreSQL 16 and Redis 7.4 on the CI ports.

```text
$ uv run pytest --cov --cov-fail-under=85
Required test coverage of 85% reached. Total coverage: 94.44%
=============== 176 passed, 7 deselected, 30 warnings in 28.30s ================
```

## Quality rules and dependencies (Q2, Q12)

- Q2. The combined diff exceeds 400 lines outside the lockfile. The adapter and comparison depend on the same two-attempt accounting, and the spec calls for a single PR with synthetic adapter, API and comparison tests.
- `openai==2.54.0` (Apache-2.0, released 2026-08-11) supplies credential discovery, typed Responses support and error classes, and retry handling. It is the final 2.x release and works with the repository's existing `httpx.MockTransport`. The 3.x SDK uses HTTPX2. Raw HTTP would require implementing authentication, retry handling and response types. [Pinned SDK release](https://pypi.org/project/openai/2.54.0/).
- The SDK requires `tqdm==4.70.2` transitively. Its distribution declares MPL-2.0 and MIT. Both new packages are pinned in `uv.lock`. [tqdm package](https://pypi.org/project/tqdm/4.70.2/).

## Paid comparison handoff

Claude reviews the models above and runs this command on the owner's instruction. Enter the current standard input and output prices when prompted. Use `--include-anthropic` only if the owner requests both vendors in this run. [OpenAI pricing](https://developers.openai.com/api/docs/pricing) · [Anthropic pricing](https://platform.claude.com/docs/en/about-claude/pricing).

```sh
docker compose run --build --rm --no-deps -e ESTIMATE_PROVIDER=fixture api python -m evals.estimate_comparison
```

The 1,024-token framing allowance carries over provisionally from T0025. For the fixed cases, the UTF-8 byte bound plus that allowance spans 2,627–2,686 tokens. Claude should verify OpenAI's reported peak input against the bound before enabling paid estimates and record the measurement with the report. When the dated OpenAI report is available, the decision note should put it alongside the T0025 Claude report (selected model `claude-sonnet-5-5`), include each report's date and entered prices, and identify the cheapest qualifying candidate.

Paid comparison and live provider calls were not run by Codex.
