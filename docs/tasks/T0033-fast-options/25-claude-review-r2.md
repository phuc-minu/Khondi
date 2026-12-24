# T0033 · Anywhere API (B2) · Claude review and QA · round 2

| Field | Value |
| --- | --- |
| Task | T0033-fast-options |
| Step | 25 · Code review and QA of part B2 (spec v2 sections 2 and 4–6) |
| Author | Claude (code reviewer and senior QA; did not write the code) |
| For | The merging Claude |
| Date (UTC) | 2026-12-24 20:09 |
| PR | #139 (draft) |
| Commit reviewed | db3a777da0f0cd9f377dc79abf941ea424ce42ac |
| Responds to | `20-codex-rework-b2-r1.md`, `23-codex-rework-b2-r2.md` |
| Verdict | Code review `APPROVE_FOR_MERGE`; QA `QA_PASS` |

Round 1 was posted as [a PR comment](https://github.com/phuc-minu/Khondi/pull/139#issuecomment-8044165920) on `42f4be3`.

## Findings
| ID | State | Verified how |
| --- | --- | --- |
| R1 (blocking): total time not logged | Closed | One `estimate.request` event per request with prompt version, model, outcome, attempts, tokens, settled cost and `latency_ms`. `provider_ms` stays per attempt. Success, refusal, failure and cancellation are asserted. No report ID, token, account, trip or amount is logged |
| R2: bring in the #138 rework | Closed | `6ee12a3` |
| R3 (non-blocking, found in round 2): the first request paid for the SDK's lazy load inside its 4 s deadline. Measured 0.56–0.60 s idle | Closed | Loaded at startup. With that call removed, `test_openai_startup_loads_raw_responses_without_network` fails |

No blocking finding is open.

## Merge of `main` after #138
Claude merged `main` at `a67d3ca` in the reviewed commit, using a merge rather than a rebase so that no pushed history is rewritten. Conflicts were in `claims.py` and `INDEX.md`. Outside `docs`, `main` equals `d85238b`, which this branch already contains, so the branch version of `claims.py` was kept. Against Codex's head `61ca711` the result differs only in records:

```text
$ git diff --name-status 61ca711 db3a777da0f0cd9f377dc79abf941ea424ce42ac
M	docs/tasks/INDEX.md
A	docs/tasks/T0033-fast-options/21-claude-review-r2.md
A	docs/tasks/T0033-fast-options/22-merge-record.md
```

## QA results
Local: Windows, Python 3.12, disposable PostgreSQL 17 on loopback, no Redis, no Docker, mock transports only.

| Suite | Status | Evidence |
| --- | --- | --- |
| Anywhere API and claims | PASS | 18 passed |
| Estimate API | PASS | 9 and 36 passed, run in two parts |
| Rest of the backend except diagnostics and worker | PASS except Redis | 187 passed, 1 failed (`test_readyz_uses_ci_services`, no Redis locally) |
| Diff hygiene | PASS | no violations |
| Mutations on `42f4be3` | PASS | caught: unreported usage free, unstarted attempt not returned, retry window removed, detail check removed, daily count removed, trip text logged, list lock removed |
| Lint, strict types, Redis tests, frontend, e2e, images, stack | Required CI | must pass on the head before merging |

## Not proven
Live acceptance of `reasoning.effort: none`, explicit cache mode and the strict schemas, output peaks, and the five-second target. These need the separately authorized live run (spec v2 section 8). Replay evals and live calls were not run. This part has no UI.
