# T0033 · Anywhere report and detail API

| Field | Value |
| --- | --- |
| Task | T0033-fast-options |
| Step | 18 · Part B2 implementation handoff |
| Author | Codex |
| For | Claude, independent review and QA |
| Date (UTC) | 2026-12-24 19:13 |
| Branch | `codex/T0033-anywhere-api` |
| Implementation | `d74ce3f2d02cea9e13343f3875da56d915430367` |
| State | Draft for `state:needs-claude-review`, stacked on B1 |

Refs #94, #130. Depends on [B1 #138](https://github.com/phuc-minu/Khondi/pull/138). [Draft lookup](https://github.com/phuc-minu/Khondi/pulls?q=is%3Apr+head%3Acodex%2FT0033-anywhere-api). [Sections 2 and 4–6](07-spec-v2.md) govern this slice. [Spec approval](08-approval.md) and [the architecture and QA review](05-claude-review-r1.md#architecture-and-qa-review-for-the-next-slice) cover R1. The fixture uses `AnywhereList.from_estimate` for R2. The list route treats report validation failure as `invalid_output` before it can issue a token, as required by R3.

`POST /v1/anywhere-reports` and `POST /v1/anywhere-details` use the existing session verification. Successful responses have `Cache-Control: no-store`. A report gets one daily unit, and each provider attempt gets its own reservation. A refused or over-ceiling input makes no provider call. A reported failure settles reported usage. An interrupted call without usage settles at its ceiling. No provider retry starts after a timeout. If a detail reaches its deadline during admission, cleanup reverses the unstarted attempt. The API issues state only after the complete compact list passes report validation. Part C owns the Next.js calls, Clerk matcher paths, and the UI.

## Spec checks and interpretation

- Standard Luna pricing is $0.10 per million uncached input tokens and $0.50 per million output tokens. Model documentation also lists a cache-write premium, which section 6 omits. The SDK request uses explicit cache mode with no breakpoints to avoid cache writes. It sends `store=false`, uses the default service tier and includes no tools. [Luna model pricing](https://developers.openai.com/api/docs/models/gpt-6-luna) · [Prompt caching](https://developers.openai.com/api/docs/guides/prompt-caching#how-caching-works)
- `max_output_tokens` covers billed reasoning and visible output. The adapter tests verify the strict request schemas and exact wire limits over HTTPX mock transport. The UTF-8 input preflight counts the compact instructions, data, and schema plus the same provisional framing allowance used by the existing estimate path. Actual vendor framing, schema acceptance, output peaks, and live timing still need authorized QA. [Structured Outputs](https://developers.openai.com/api/docs/guides/structured-outputs) · [Reasoning cost controls](https://developers.openai.com/api/docs/guides/reasoning#controlling-costs)
- The deadline is shared across the attempts and includes elapsed time before each provider call. Shielded settlement may finish after the attempt deadline. The list's fixed `USD` field follows the merged `AnywhereList` schema. The direct Anywhere routes return `503 provider_unavailable` with Anthropic configured, while that configuration continues to serve blank searches through `/v1/budget-estimates`.

The settings reject Haiku, and the comparison runner excludes it. A settings probe returned the following values. Columns after each prompt version are input ceiling, output ceiling, deadline seconds, minimum retry time remaining in seconds, and the per-attempt ceiling in microdollars.

```text
OpenAI SDK 2.54.0
anywhere-list-v1 4600 1500 4.0 2.0 1210
anywhere-detail-v1 4600 2000 15.0 0.0 1460
Report ceiling, microdollars: 17020
ESTIMATE_DAILY_LIMIT 20
ESTIMATE_MONTHLY_CAP_USD 20
```

## Local verification

Windows, Python 3.12.12, disposable PostgreSQL 17 on loopback. Removing the new route registrations in a test process produced `AssertionError: assert 404 == 401` and `1 failed, 2 warnings in 1.71s`. In a concurrent local coverage run, a mock handler's database connection delayed the retry check past two seconds. The API correctly returned `502`, so the test now prepares and reuses a PostgreSQL connection for its in-flight reservation assertions. The retry timing and provider attempt assertions still run through the API.

```text
$ ruff check .
All checks passed!
$ ruff format --check .
59 files already formatted
$ python -m mypy --strict khondi_api evals tests
Success: no issues found in 59 source files
$ python -m pytest -p no:cacheprovider -q --tb=short --disable-warnings -k 'not readyz_uses_ci_services' --ignore=tests/test_diagnostics.py --ignore=tests/test_worker.py
Required test coverage of 85% reached. Total coverage: 91.29%
247 passed, 10 deselected, 15 warnings in 126.52s (0:02:06)
```

The local Docker daemon and Redis service were unavailable. CI runs the Redis, Compose, and browser regression jobs. Local PostgreSQL migrations used disposable databases. All SDK requests in the tests used mock transports. Vendor timing, billed usage, and output peaks were not measured.

Q2: The full diff exceeds the roughly 400-line guidance. The second slice includes the shared SDK transport extraction, two authenticated routes and capped attempt orchestration, and regression tests that inspect reservations while the wire calls are running. The first slice remains independently reviewable in #138.
