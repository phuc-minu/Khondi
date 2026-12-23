# T0029 · OpenAI adapter and cross-vendor comparison · Claude review and QA · round 1

| Field | Value |
| --- | --- |
| Task | T0029-openai-adapter |
| Author | Claude (code reviewer and senior QA) |
| Date (UTC) | 2026-12-23 |
| PR | #114 |
| Commit reviewed | db0c50fd1168d06dac41f1600925ac61c8519383 |
| Verdict | `APPROVE_FOR_MERGE` |

This record was written after the merge, on the same day, from the review done before it. It states only what was checked then. It is not a re-review.

## What was reviewed
Diff against spec v1: `OpenAIEstimateProvider` mirrors the Claude adapter (Responses API, strict JSON schema, hard-coded `https://api.openai.com/v1`, 20 s timeout, shared two-attempt budget, input ceiling with a 1,024-token framing allowance, errors mapped to the same `ProviderFailure` kinds); settings, routes, compose pass-through of an empty `OPENAI_API_KEY`; the vendor-aware comparison script; `openai==2.54.0` with licence and reason in the handoff. No credential read or logged. The OpenAI candidates and prices were checked against OpenAI's official pages before the paid run. 0 unresolved review threads.

## QA evidence
Quality gates run [51406065703](https://github.com/phuc-minu/Khondi/actions/runs/51406065703) on the reviewed SHA: all nine required checks passed (detect, diff-hygiene, repo-tooling, secret-scan, backend, frontend, images, e2e, stack). The run's logs hold the test, coverage and axe output. No local test run is claimed.

## Findings
None blocking. Follow-up: N2 (peak input against the bound) was owed after the paid run and is now recorded in [05-model-decision.md](05-model-decision.md): peak 310 tokens for the selected model, inside the bound.

## Verdict
`APPROVE_FOR_MERGE` on the reviewed SHA. No UI design change, so no designer review; the code was written by Codex, so no separate cross-check applies.
