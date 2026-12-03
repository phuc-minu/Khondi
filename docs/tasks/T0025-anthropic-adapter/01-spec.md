# T0025 · Claude estimate adapter and model comparison · Spec

| Field | Value |
| --- | --- |
| Task | T0025-anthropic-adapter |
| Step | 1 · Spec (Gate 1 proposal, under ADR-0002 v2) |
| Author | Claude (architect) |
| For | Phil (approval), then Codex (implementation) |
| Date (UTC) | 2026-12-03 |
| Spec version | v1 |
| Related | #97, epic #94; [ADR-0002 v2](../../architecture/ADR-0002-signed-in-ai-budgeting.md) sections 5, 6, 7 and 8; T0021 (port, prompt, fixture), T0022 (limits and spend reservation, finding N3), T0024 (`/budget`) |

## Goal
Real AI estimates from Claude, behind the existing `EstimateProvider` port, with the model chosen by a small, capped comparison of current Claude models on fixed New Orleans cases. The adapter must keep every cost limit the API relies on.

## Decisions this spec records
- **O3 (Product Owner, 2026-12-03):** the vendor is **Anthropic (Claude)**, chosen with a comparison. This narrows ADR-0002 section 5's three-vendor bake-off to a comparison across Claude models. The port stays vendor-neutral, so another vendor can be added later as its own adapter.
- **Credentials (recommended by Claude; confirmed by approving this spec):** the adapter uses the Anthropic SDK's standard credential chain and never reads a key itself. Locally, and for the comparison, that is a temporary `ANTHROPIC_API_KEY` in the git-ignored repo-root `.env`, in a dedicated Claude Console workspace with a monthly spend limit. For hosted and CI use, Workload Identity Federation will be configured later, with no code change. Configuring federation needs the Azure and credentials approvals, which this spec does not grant.
- **Not an Agent:** each estimate is one bounded Messages API call with structured output. No Managed Agents, tools or multi-turn loops.

## Scope
**In scope**

1. **Dependency (Q12):** the official `anthropic` Python SDK, exact version at least two weeks old, pinned in `uv.lock`, with licence and reason in the handoff.
2. **Settings** (`settings.py`, `.env.example`, `compose.yaml` pass-through to the `api` service):
   - `ESTIMATE_PROVIDER: Literal["fixture", "anthropic"] = "fixture"`;
   - `ESTIMATE_MODEL: str | None`, required when the provider is `anthropic` (startup fails clearly otherwise);
   - `ESTIMATE_EFFORT: Literal["low", "medium", "high"] = "low"`.
   - Credentials are **not** settings. Pass through `ANTHROPIC_API_KEY` and the Workload Identity Federation variables to the `api` container in `compose.yaml` as empty-by-default names, and never reference them in Khondi code.
   - `CI` and `.env.example` keep `ESTIMATE_PROVIDER=fixture`.
3. **Adapter** `khondi_api/estimates/anthropic.py`, class `AnthropicEstimateProvider` implementing `EstimateProvider`:
   - One `AsyncAnthropic` client created once, with a 20-second timeout and `max_retries=1` (ADR: one retry on 429 or 5xx).
   - **Request:** model `ESTIMATE_MODEL`; the T0021 `SYSTEM_PROMPT`; one user message `user_message(request)`; `max_tokens = ESTIMATE_MAX_OUTPUT_TOKENS`; `output_config` with `effort = ESTIMATE_EFFORT` and a JSON-schema format built from `output_schema()`. If structured outputs rejects any part of `ProviderEstimate`'s generated schema (for example the `Decimal` representation), add a separate, equivalent output schema used only for the request. Validation still goes through `ProviderEstimate`.
   - **Response:** check `stop_reason` before reading content. `end_turn` → parse the text block with T0021's shared `parse_provider_output`; a `None` result → `ProviderFailure("invalid_output")`. `max_tokens` → `invalid_output`. `refusal` → `unavailable` (logged as `refused`, not retried). Usage comes from `response.usage`: input and output tokens, latency measured around the call, `model` from the response, and `PROMPT_VERSION`.
   - **Errors, most specific first (Q6):** `RateLimitError` → `rate_limited`; `APITimeoutError` → `timeout`; `InternalServerError` and `APIConnectionError` → `unavailable`; `AuthenticationError`, `PermissionDeniedError`, `NotFoundError` and `BadRequestError` → `unavailable`, with an error-level log of the class name only (a configuration problem). Nothing else is caught.
   - **Input ceiling (T0022 finding N3):** before calling, compute an upper bound on input tokens as the UTF-8 byte length of the system prompt plus the user message plus the request's output-schema JSON plus a fixed allowance for message framing, documented from the comparison's measurements. If the bound exceeds `ESTIMATE_MAX_INPUT_TOKENS`, return `unavailable` without calling. The output side is capped by `max_tokens`. Together these keep actual cost at or below the spend reservation.
   - **Telemetry:** the same `estimate.provider` span and log fields as the fixture adapter. Never the prompt, trip fields, response text or any credential.
   - **Data:** only the `EstimateInput` trip fields leave Khondi. No identity, no Clerk data.
   - `routes.get_provider` builds the configured adapter. The fixture adapter is unchanged.
4. **Comparison** (`backend/evals/estimate_comparison.py` with `backend/evals/estimate_cases.json`), run manually by the owner, never in CI:
   - **20 fixed cases:** typical and impossible budgets; 1 and 14 nights; 1 to 8 adults with children; origins near and far (for example `MSY`, `Chicago`, `San Francisco Bay Area`, `Anchorage`, `Honolulu`); unusual origin text, including an injection attempt.
   - **Candidates:** `claude-haiku-5-5`, `claude-sonnet-5-5` and `claude-opus-5-5`, each at `ESTIMATE_EFFORT=low`. Each case runs once per candidate through the real adapter.
   - **Plausibility bands** per category, scaled per person and per night, are set in `estimate_cases.json` from the approved $3,000 sample: for example lodging per room-night and food per person per day, with flights by origin distance band. Claude reviews the bands before the paid run.
   - **Metrics per candidate:** schema-valid rate after one retry; the share of lines inside the bands; refusal count; latency p50 and p95; input and output tokens; cost, computed with prices that the operator enters at run time from Anthropic's pricing page (recorded in the report with the date).
   - **Selection rule:** choose the cheapest candidate with 100% schema-valid results after one retry, no refusals on legitimate cases, and at least 95% of lines inside the bands. If none qualifies, the report says so and no default is chosen.
   - **Hard budget:** the script stops before any call that could push the run's total actual cost past **$5.00**, counting each call's worst case from the ceilings.
   - **Output:** a Markdown report printed to stdout, with no prompts, trip text or credentials beyond the case IDs. Codex adds it to `docs/tasks/T0025-anthropic-adapter/` as evidence.
   - **The owner runs it** with one documented command, `docker compose run --rm api python -m evals.estimate_comparison` or the `uv` equivalent, after putting the key in `.env`. Agents never read the key.
5. **Tests (CI, no network, no key):** the adapter tested through the real `AsyncAnthropic` client with an `httpx.MockTransport` that returns synthetic Messages API responses (labelled synthetic, not recordings). Cases:
   - success;
   - malformed JSON;
   - a missing category;
   - `stop_reason` `max_tokens` and `refusal`;
   - 429, retried once and then rate limited;
   - 500;
   - timeout;
   - 401 and 404;
   - the input-ceiling refusal;
   - telemetry fields only, and the request body containing no identity;
   - settings validation for `anthropic` without a model.

   Plus a unit test of the comparison's selection rule and its $5 stop, using synthetic results.

**Out of scope:** Workload Identity Federation setup, Azure provisioning and any deployment; other vendors; prompt changes beyond what structured outputs needs (any prompt change bumps `PROMPT_VERSION`); the T0026 full end-to-end path and live check.

## Acceptance criteria
1. With `ESTIMATE_PROVIDER=fixture` (default and CI), behaviour is unchanged and no network call is made.
2. With `anthropic`, every response and error type maps exactly as in Scope 3, with no unhandled exception, and the request carries only trip fields.
3. The adapter never sends a request whose input bound exceeds `ESTIMATE_MAX_INPUT_TOKENS`, and `max_tokens` equals `ESTIMATE_MAX_OUTPUT_TOKENS`, so actual cost stays within the T0022 reservation.
4. Telemetry and logs contain no prompt, trip text, response text or credential.
5. The comparison script refuses to exceed $5.00 total and implements the selection rule. Its report states which model, if any, qualifies.
6. `ruff`, `mypy --strict`, `pytest --cov --cov-fail-under=85` and all CI jobs pass, with real output in the handoff (Q10).

## Owner actions (hard boundary; not done by agents)
1. Create a Claude Console workspace (for example `khondi-dev`) with a monthly spend limit at or below the O4 cap.
2. Create a service account for the app (for example `khondi-api`, organization role `developer`, never `admin`), and a temporary API key linked to that service account and limited to the `khondi-dev` workspace (for example `khondi-api-comparison`). Do not use an Admin API key. Put the key only in the repo-root `.env` as `ANTHROPIC_API_KEY`. If creating a service account is not possible, a workspace key is an acceptable fallback for the comparison. The later federation rule targets the same service account.
3. Approve the comparison spend of **at most $5** (approving this spec approves it), run the one command, and share the printed report. Delete or rotate the key afterwards if you like.
4. Later, with separate approval: Workload Identity Federation for the hosted app and CI.

## Size
About 250–350 lines of non-test code including the comparison script, plus tests and case data. One PR. Codex says so if it is larger.

## Approval request
Phil, please approve **T0025 spec v1**, including the comparison spend of at most $5, by replying "I approve T0025 spec v1 as written", as you did for T0024.
