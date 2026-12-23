# T0029 · OpenAI estimate adapter and cross-vendor comparison · Spec

| Field | Value |
| --- | --- |
| Task | T0029-openai-adapter |
| Step | 1 · Spec (Gate 1 proposal, under ADR-0002 v2) |
| Author | Claude (architect) |
| For | Phil (approval), then Codex (implementation) |
| Date (UTC) | 2026-12-23 |
| Spec version | v1 |
| Related | epic #94, #96 (T0026); T0021 (port), T0025 (Claude adapter and comparison); [ADR-0002 v2](../../architecture/ADR-0002-signed-in-ai-budgeting.md) sections 5–8 |

## Decision this spec records
- **Owner direction (2026-12-23):** compare models from **both Anthropic and OpenAI**. The owner now holds a key for each (an earlier instruction to use only an OpenAI key was withdrawn the same day). This amends O3 (Claude only, 2026-12-03), which narrowed ADR-0002 section 5's multi-vendor bake-off. The vendor-neutral `EstimateProvider` port was built for this, so no port change is expected.
- **Sequencing:** the Claude-only T0025 comparison is run first, under the T0025 approval (at most $5, merged in #108), and its report is the Claude evidence. T0029 adds the OpenAI adapter and an OpenAI comparison with its own cap. The final model choice reads both reports and picks the cheapest qualifying candidate across vendors.
- **The Claude adapter stays.** Nothing from T0025 is removed. Vendors are chosen by configuration.

## Scope
**In scope**

1. **Dependency (Q12):** the official `openai` Python SDK, exact version at least two weeks old, pinned in `uv.lock`, with licence and reason in the handoff.
2. **Settings** (`settings.py`, `.env.example`, `compose.yaml`):
   - `ESTIMATE_PROVIDER: Literal["fixture", "anthropic", "openai"] = "fixture"`. The existing `ESTIMATE_MODEL` and price settings apply to whichever vendor is selected, with the same startup checks as `anthropic`.
   - `ESTIMATE_EFFORT` keeps its meaning where the model supports a reasoning-effort setting; where it does not, the adapter ignores it and says so in the handoff.
   - Credentials are **not** settings. Pass `OPENAI_API_KEY` through to the `api` container in `compose.yaml` as an empty-by-default name. Khondi code never reads or logs it.
3. **Adapter** `khondi_api/estimates/openai.py`, class `OpenAIEstimateProvider` implementing `EstimateProvider`, mirroring `AnthropicEstimateProvider`:
   - One `AsyncOpenAI` client with a 20-second timeout and one retry on 429 or 5xx, sharing the retry budget with the invalid-output retry exactly as the Claude adapter does.
   - **Request:** the T0021 `SYSTEM_PROMPT` and `user_message(request)`, strict JSON-schema structured output built from `output_schema()`, and an output cap equal to `ESTIMATE_MAX_OUTPUT_TOKENS`. Use the API that supports strict structured outputs for the chosen models (Responses or Chat Completions); Codex records which and why.
   - **Response and errors:** the same mapping as T0025 Scope 3: incomplete or truncated output, refusal, malformed JSON and a missing category → the same `ProviderFailure` kinds; rate limit, timeout, server and connection errors → `rate_limited`, `timeout`, `unavailable`; authentication, permission, not-found and bad-request errors → `unavailable` with an error-level log of the class name only. Nothing else is caught.
   - **Input ceiling (T0022 finding N3):** the same upper-bound rule against `ESTIMATE_MAX_INPUT_TOKENS` before any call, with a framing allowance justified from the comparison's measured peak input.
   - **Telemetry and data:** identical to the Claude adapter. Only `EstimateInput` trip fields leave Khondi. Never prompts, trip text, response text or credentials in logs or spans.
   - `routes.get_provider` builds the adapter that `ESTIMATE_PROVIDER` names.
4. **Comparison across vendors** (`backend/evals/estimate_comparison.py`, `estimate_cases.json`):
   - Generalise the existing script so each candidate is a (vendor, model) pair. A candidate whose vendor key is absent is **skipped and reported as skipped**, never treated as a failure. The run this spec approves covers the OpenAI candidates; Claude candidates run in the same run only if the operator asks, and then count against the same cap.
   - **OpenAI candidates:** three models chosen by Codex from OpenAI's current models page at run time, one small and fast, one mid, one top. Codex records the page URL, the date and the exact model IDs in the handoff. **Claude reviews the list before the paid run.** Claude candidates stay as in T0025.
   - The 20 cases, plausibility bands, metrics, selection rule and report format are unchanged, plus a Vendor column. The selection rule still picks the cheapest candidate that qualifies. When the T0025 Claude report and the OpenAI report both exist, the decision note compares them side by side, with each report's date and prices.
   - **Hard budget:** one **$5.00** cap for each run, across the vendors in that run, counted from each call's worst case as in T0025. Prices are typed in at run time from each vendor's official pricing page and recorded with the date.
   - Same output rules: a Markdown report on stdout with no prompts, trip text or credentials.
   - **Who runs it:** Claude runs it on the owner's instruction, with prices verified from the vendor's official page, because the owner delegated the runs. Each key stays in the git-ignored `.env`. No agent reads, prints or copies it.
5. **Tests (CI, no network, no key):** the adapter through the real `AsyncOpenAI` client with an `httpx.MockTransport` returning synthetic responses (labelled synthetic), covering the same cases as T0025 Scope 5: success; malformed JSON; missing category; truncated and refused output; 429 retried once then rate limited; 500; timeout; 401 and 404; the input-ceiling refusal; telemetry fields only; no identity in the request body; settings validation for `openai` without a model. Plus comparison tests: a skipped vendor is reported as skipped, the $5 stop holds across vendors, and the selection rule picks across vendors.

**Out of scope:** Azure or hosted OpenAI endpoints, any federation or hosting credentials, other vendors, prompt changes beyond what structured outputs needs (a change bumps `PROMPT_VERSION`), turning live estimates on in a deployed environment, the T0026 end-to-end path and live check.

## Acceptance criteria
1. With `ESTIMATE_PROVIDER=fixture` (default and CI), behaviour is unchanged and no network call is made. With `anthropic`, behaviour is unchanged from T0025.
2. With `openai`, every response and error type maps as in Scope 3, with no unhandled exception, and the request carries only trip fields.
3. No request is sent whose input bound exceeds `ESTIMATE_MAX_INPUT_TOKENS`, and the output cap equals `ESTIMATE_MAX_OUTPUT_TOKENS`, so actual cost stays inside the T0022 reservation.
4. Logs, spans and reports contain no prompt, trip text, response text or credential.
5. The comparison stops before exceeding $5.00 in total, skips vendors without a key, and reports which model qualifies, if any.
6. `ruff`, `mypy --strict`, `pytest --cov --cov-fail-under=85` and every CI job pass, with real output in the handoff (Q10).

## Owner actions (hard boundary; not done by agents)
1. Create a dedicated OpenAI API key for Khondi (a project key with a monthly spend limit at or below the O4 cap, not a personal or admin key). Put it only in the repo-root `.env` as `OPENAI_API_KEY`. Do not paste it into chat, issues or PRs.
2. Approve the OpenAI comparison spend of **at most $5** (merging this spec approves it). The Claude comparison's own $5 was approved by T0025.
3. Keep the Anthropic key in `.env` too if you want Claude candidates in the same run. It is not needed for the OpenAI run.
4. Hosted use of any vendor key needs separate credential and Azure approvals that this spec does not grant.

## Size
About 200–300 lines of non-test code plus tests. One PR. Codex says so if it is larger.

## Approval request
Phil, please merge this spec PR to approve **T0029 spec v1**, including an OpenAI comparison spend of at most $5. Codex will not start before then.
