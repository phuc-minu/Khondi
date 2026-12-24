# T0034 · Azure launch Bicep draft · Claude review and QA after rebase

| Field | Value |
| --- | --- |
| Task | T0034-azure-launch |
| Step | 05 · Code review and QA, re-run after rebase (no rework round was needed) |
| Author | Claude (independent code reviewer and senior QA) |
| For | the merging Claude |
| Date (UTC) | 2026-12-24 15:52 |
| PR | #128 |
| Commit reviewed | 8bf58d910a2dd11f330c559cf15d469d2997beb3 |
| Responds to | `02-codex-handoff.md` |
| Verdict | `APPROVE_FOR_MERGE` (code review) · `QA_PASS` |

## Summary
No blocking finding. The verdicts in `03-claude-review-r1.md` (on 9d28223) became void when the branch was rebased onto #129 and #133, so review and QA ran again. `git diff` of `backend` and `infra` against the merge base gives the same stable patch-id (`5a8290e971d9488e4d3f74df074fea5137d09404`) before and after the rebase. The code that arrived from `main` (`estimates/anywhere.py` and its test) reads no settings and does not use Redis.

## Findings
No new finding. R1–R4 from `03-claude-review-r1.md` stay non-blocking and are tracked in #132, which is open and must be settled before any rollout.

## Authorization and scope
Unchanged from `03-claude-review-r1.md`: there is no spec or spec PR, and Gate 1 rests on the Product Owner's chat instructions quoted there, including "merge #128 when ready but don't deploy anything yet". The diff stays inside them. No deployment, what-if, provisioning, migration, DNS edit, Azure action or paid call was run.

The diff is over 400 changed lines (Q2). The reason in `01-codex-handoff.md` is accepted.

## QA results

| Suite | Command | Status | Evidence |
| --- | --- | --- | --- |
| Backend lint, format, types | CI `backend` | PASS | "All checks passed!", "50 files already formatted", "no issues found in 50 source files" |
| Backend unit + integration | CI `backend` | PASS | 220 passed, 9 deselected |
| Stack tests | CI `stack` | PASS | 9 passed, 220 deselected |
| Frontend unit | CI `frontend` | PASS | 12 files, 116 tests passed |
| Playwright E2E | CI `e2e` | PASS | 4 passed and 138 passed |
| Hygiene and secrets | CI `diff-hygiene`, `secret-scan` | PASS | "no violations", "no leaks found" |
| Bicep build (local, Bicep 0.46.1) | `bicep build` per file, `build-params` with synthetic inputs, output discarded | PASS | exit 0 for all five templates and the parameter file |
| Local pytest | — | NOT RUN (CI covers it) | |
| Replay evals | — | NOT RUN (no estimate or prompt change) | |
| Azure what-if or deployment | — | NOT RUN (not authorized) | |

CI run on the reviewed SHA: https://github.com/phuc-minu/Khondi/actions/runs/51617089035 (all nine required checks green). No UI change, so no designer review. Codex wrote the code, so no Codex cross-check is needed.

## Acceptance criteria coverage
| # | Criterion | Verified how | Result |
| --- | --- | --- | --- |
| 1 | API starts and is ready without Redis; PostgreSQL still required | `test_api_without_redis` in CI | pass |
| 2 | Diagnostics require Redis | `test_redis_required_only_for_diagnostics` in CI | pass |
| 3 | Templates default to West US 3 and compile | diff and local build | pass |
| 4 | Nothing deployed by merging | `.github/workflows` holds only quality gates and label sync, with the implementation diff adding none | pass |

## Next step
The merging Claude completes `06-merge-record.md`.
