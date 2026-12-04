# T0025 · Claude estimate adapter and model comparison · Claude review and QA · round 1

| Field | Value |
| --- | --- |
| Task | T0025-anthropic-adapter |
| Step | 04 · Code review and QA, round 1 |
| Author | Claude (code reviewer and senior QA) |
| For | The merging Claude |
| Date (UTC) | 2026-12-04 |
| PR | #109 |
| Commit reviewed | f5963c4475b4746d73edd8c1c356c84a595f88f9 |
| Responds to | `03-codex-handoff.md` |
| Verdict | `APPROVE_FOR_MERGE` |

## Summary
The adapter builds spec v1, approved by the owner's merge of #108. Each estimate is one bounded Messages API call with JSON-schema structured output, behind the existing `EstimateProvider` port. Every stop reason and SDK error maps to the typed failures. The cost accounting is conservative enough that the T0022 spend reservation always covers real usage. The comparison script implements the selection rule and stops before $5. No real API call was made. No blocking findings.

## Findings
| ID | Severity | Rule | File:line | Problem | Follow-up |
| --- | --- | --- | --- | --- | --- |
| N1 | non-blocking | ADR-0002 §8 | `compose.yaml` (`ANTHROPIC_API_KEY: ${ANTHROPIC_API_KEY:-}`) | When unset, Compose passes the key as an empty string. In the Anthropic SDK an API-key variable, even an empty one, takes precedence over the Workload Identity Federation variables, so this pass-through would shadow federation in a Compose run. | When federation is configured, stop passing an empty key (omit the variable unless it is set). No effect today. |
| N2 | non-blocking | spec Scope 3 (input ceiling) | `anthropic.py` `_FRAMING_TOKENS = 1024` | The allowance for structured-output instructions and framing is provisional. | Confirm against the comparison report's "Peak input" column before enabling live estimates; adjust the allowance or `ESTIMATE_MAX_INPUT_TOKENS` if it is exceeded. |
| N3 | non-blocking | Q6 | `routes.py` `get_provider` | `assert isinstance(client, AsyncAnthropic) and model is not None` narrows types with an assert, as in T0022 N2. Settings validation guarantees the model, and startup creates the client. | Replace with an explicit check that raises, in a later cleanup. |
| N4 | non-blocking | — | `service.py` outer `asyncio.timeout(20)` and the SDK's `timeout=20` with one retry | The outer per-attempt timeout equals the SDK timeout, so the SDK's own retry rarely finishes inside it. The cost is safe: `attempt.cost_microdollars` is preset to the full two-attempt ceiling before the call, so a cancelled call settles conservatively. It only shortens worst-case latency. | Revisit when tuning latency. |
| N5 | non-blocking | — | `backend/Dockerfile` | `evals/` ships in the runtime API image so the owner can run the comparison through Compose. | Move it to a separate image or a dev-only target later if image size matters. |

## Code review checklist
- [x] Q1 Spec v1 scope. Settings: `ESTIMATE_PROVIDER` gains `anthropic`, plus `ESTIMATE_MODEL` and `ESTIMATE_EFFORT`. A validator requires a model **and positive prices** when the provider is `anthropic`, so a $0 price cannot disable the cap. Credentials are only Compose pass-through names; Khondi code never references them.
- [x] Q2 About 400 lines of non-test code including the comparison script, plus 231 lines of tests.
- [x] Q4, Q5 Nothing unfinished; the fixture provider is unchanged and stays the default and CI provider.
- [x] Q6 Exceptions caught most-specific first. `RateLimitError` → `rate_limited`; `APITimeoutError` → `timeout`; 5xx, overloaded and connection errors → `unavailable`; 401, 403, 404 and 400 → `unavailable` with an error log of the class name only. No broad catch.
- [x] Q7 Model output goes through T0021's shared `parse_provider_output`. `stop_reason` is checked before content: `refusal` → `unavailable` (flagged `refused`, not retried); `max_tokens` or anything else → `invalid_output`.
- [x] Q8 mypy strict clean (see N3).
- [x] Q9 The handoff shows new tests failing before the implementation. 149 backend tests pass.
- [x] Q12 `anthropic==0.116.0` pinned in `uv.lock`, justified in the handoff.
- [x] Q14 The `estimate.provider` span and log keep the T0021 field set plus the `refused` outcome; no prompt, trip text, response or credential.
- [x] Q15 No credential anywhere. Tests use `httpx.MockTransport` with synthetic responses.

## Cost-safety review (T0022 N3)
- **Input:** before each call, the UTF-8 bytes of the system prompt, the request's output schema and the user message, plus a 1,024-token framing allowance, must fit `ESTIMATE_MAX_INPUT_TOKENS`, or the adapter returns `unavailable` without calling. Bytes bound tokens from above.
- **Output:** `max_tokens = ESTIMATE_MAX_OUTPUT_TOKENS`.
- **Retries:** the SDK's retry (`max_retries` = remaining attempts − 1) and the service's invalid-output retry share one two-attempt budget per request, which matches the reservation's ×2. When the SDK's retry count is unknown, the full remaining budget is counted as used. Failures without usage are charged at the per-attempt ceiling. A cancelled call settles at the full two-attempt ceiling. Settlement therefore never undercounts.

## Comparison review
- **Plausibility bands** checked against the approved $3,000 sample: Flights domestic $200–800 per person (sample $450); Lodging $90–450 per room-night, rooms = ⌈party/2⌉ (sample $350); Food $20–100 per person-day (sample about $56); Local transport $0–60 (about $31); Activities $0–95 (about $44); Other $0–40. Approved for the paid run.
- **Cases:** 20 fixed cases, including impossible budgets, 1 and 14 nights, up to 8 adults with children, origins local to remote, and unusual and injection origins (marked non-legitimate for the refusal count).
- **Selection:** the cheapest by accounted cost among candidates with 20/20 valid, zero legitimate refusals and at least 95% plausible lines. Candidates cut off by the cap cannot qualify.
- **Cap:** stops before any case whose worst case (2 × per-call ceiling) would push the accounted total past $5.00.
- **Prices:** typed in at run time and printed with the report.

## QA results (f5963c4)
| Suite | Status | Evidence |
| --- | --- | --- |
| Backend lint, format, types | PASS | `All checks passed!`; `45 files already formatted`; `Success: no issues found in 45 source files` |
| Backend unit and integration (PostgreSQL 16, Redis 7.4) | PASS | `149 passed, 7 deselected`; `Total coverage: 93.52%` |
| frontend, e2e (keyless and configured), images, stack, repo-tooling, secret-scan, diff-hygiene | PASS | [run 47356211226](https://github.com/phuc-minu/Khondi/actions/runs/47356211226), all 9 required jobs green; no review threads open |
| Replay or live eval | NOT RUN (by design) | The paid comparison is the owner's manual step after merge |

## Merge gate items
- [x] Reviewer session did not write the code
- [x] Not a UI change
- [x] Hard boundary: the provider credential and paid calls are approved by the owner's merge of spec PR #108, which covers a comparison of at most $5 that he runs himself. No call was made here. Federation, Azure and deployment are not touched.
- [x] PR body uses `Refs #97`, `Refs #94`, no closing keyword

## Next step
`APPROVE_FOR_MERGE` on `f5963c4`. The merging Claude writes `05-merge-record.md`, marks the PR ready and merges. #97 closes after `e2e` passes on `main`. Live use waits for the comparison report and N2.
