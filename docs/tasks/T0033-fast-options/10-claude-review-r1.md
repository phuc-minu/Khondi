# T0033 · Timeout accounting (#131) · Claude review and QA · round 1

| Field | Value |
| --- | --- |
| Task | T0033-fast-options |
| Step | 10 · Code review and QA, round 1 (spec v2 section 1) |
| Author | Claude (code reviewer and senior QA; did not write the code) |
| For | Codex |
| Date (UTC) | 2026-12-24 16:39 |
| PR | #134 (draft) |
| Commit reviewed | aca6bfcaa77738c91711814fd0af233ef701ced7 |
| Responds to | `09-codex-handoff.md`, `11-codex-ci-rework.md` |
| Verdict | Code review `CHANGES_REQUIRED`; QA `CHANGES_REQUIRED` |

Step 10 was reserved for this review. It was written after step 11, because the head moved while the review was running.

## Summary
The accounting behaves as section 1 describes, and all required checks are green. Two findings block: regression tests that section 1 requires are not in the repository, and the new service-level retry of 5xx and connection errors has no test. Both fixes are test-only.

## Findings
| ID | Severity | Rule | File:line | Problem | Required fix |
| --- | --- | --- | --- | --- | --- |
| R1 | blocking | Q1, Q9 | `backend/tests/test_estimate_accounting.py:431` | Section 1 requires client-disconnect and task-cancellation regression tests for both adapters, on the first attempt and after a charged failed attempt. There is no client-disconnect test. `ConnectionResetError` raised by a stub provider is not one, and the stub bypasses both adapters, so `vendor` only selects the paid path. The one route-level cancellation test cancels during settlement, on the fixture provider, not during a provider call. | Add tests through the route with each real adapter over a mock transport: cancellation and client disconnect, first and second attempt. Assert spent, reserved and in-flight rows. |
| R2 | blocking | Q9 | `openai.py:120`, `anthropic.py:109`, `service.py:136` | The SDK used to retry 5xx and connection errors; the service now does, through `retryable=True`. The PR changed those expected call counts from 2 to 1 and added no replacement at service level. With `retryable=True` removed from the `unavailable` branch of both adapters, all 97 estimate tests still pass. | Test that a 500 (and 529 for Anthropic) and a connection error are each attempted twice through the service, with the expected spend, and that a timeout is attempted once. |
| R3 | non-blocking (medium) | Q11 | `service.py:136` | The service retries at once. The SDK waited and honored `retry-after`. A rate-limited retry is now likely to fail again and retain a second worst-case charge. | Add a short bounded delay that honors `retry-after`, or file a follow-up. |
| R4 | non-blocking (low) | Q11 | `backend/evals/estimate_comparison.py:293-298` | The comparison runner relied on SDK retries. It now retries only invalid output, so transient failures count against a model, unlike production. | Fix or file a follow-up before the next comparison run. |

## Resolved during review
- On `5015d6d`, `backend` failed in [run 51617513473](https://github.com/phuc-minu/Khondi/actions/runs/51617513473): `test_cancel_during_settlement`, `assert 0 == 250`. Settlement was lost when the request was cancelled. `aca6bfc` shields settlement, lease release and engine disposal. I ran the strengthened test against the `5015d6d` versions of `routes.py` and `limits.py`: it failed with the same assertion. On `aca6bfc` it passed 5 of 5 times and in CI.

## Code review checklist
- Scope is section 1 only. No migration, secret, route, web, dependency or CI change (Q1-Q3, Q12, Q16).
- Each adapter call makes one wire attempt. Unknown usage keeps one worst case, reported usage replaces it, a timeout is not retried and an input-ceiling refusal is free.
- Stale reservations move to spent under the month lock. A late settlement finds no reservation and cannot count twice.
- No new logging, secrets or personal data (Q14, Q15). The PR body uses `Refs` with no closing keyword.

## QA results
Local: Windows, Python 3.12.12, `UV_PROJECT_ENVIRONMENT=%TEMP%\khondi-t0032-venv`, CI settings from `quality.yml`, a disposable PostgreSQL 17 cluster on loopback port 55433, no Redis, no Docker. No provider calls.

| Suite | Status | Evidence |
| --- | --- | --- |
| `ruff check`, `ruff format --check`, `mypy --strict khondi_api evals tests` | PASS | 51 files |
| `check_diff_hygiene.py origin/main` | PASS | no violations |
| Full backend, local | PASS except Redis | 226 passed, 1 failed, 18 errors, all for the absent Redis; 89.05% coverage |
| Estimate API, both adapters, accounting | PASS | 97 passed |
| New accounting tests against `main` | FAIL as expected | 24 failed |
| Uncommitted probe: cancel, double cancel, real uvicorn client disconnect; both adapters; first and second attempt | PASS | 12 of 12. Spent 13500 (first) or 14100 (second) microdollars, reserved 0, leases 0 |
| Mutation: no 5xx/connection retry | tests did not catch it | 97 passed (R2) |

CI on `aca6bfc`, [run 51618464300](https://github.com/phuc-minu/Khondi/actions/runs/51618464300): all nine checks `success`.

| Job | Result |
| --- | --- |
| `backend` | 245 passed, 9 deselected, 94.22% coverage |
| `frontend` | 116 passed |
| `e2e` | 4 keyless and 138 Playwright tests passed |
| `stack` | 9 passed |
| `repo-tooling` | 55 passed |
| `detect`, `diff-hygiene`, `secret-scan`, `images` | success |

Replay evals and live calls: not run.

## Merge gate items
- [x] Reviewer session did not write this code
- [x] Not a UI change
- [x] Accounting change is approved as A5 of spec v2 (#133); no other hard-boundary item
- [x] All required checks green on the reviewed SHA; branch up to date with `main`
- [ ] No open blocking finding: R1 and R2 are open
- [ ] R3 and R4 fixed or linked to follow-up issues

## Next step
Codex fixes R1 and R2 and answers every finding by ID in the next rework file. Round 2 reviews that head.
