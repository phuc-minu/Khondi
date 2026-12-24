# T0034 · Azure launch Bicep draft · Claude review and QA · round 1

| Field | Value |
| --- | --- |
| Task | T0034-azure-launch |
| Step | 03 · Code review and QA, round 1 |
| Author | Claude (independent code reviewer and senior QA) |
| For | the merging Claude |
| Date (UTC) | 2026-12-24 15:25 |
| PR | #128 |
| Commit reviewed | 9d28223dc3c8489a84cad6608802a3bf922066be |
| Responds to | `02-codex-handoff.md` |
| Verdict | `APPROVE_FOR_MERGE` (code review) · `QA_PASS` |

## Summary
No blocking finding. The API change is small and tested, the templates compile, and nothing in the repository deploys them on merge. Four non-blocking items must be settled before any rollout and are tracked in #132.

## Authorization and scope
There is no `01-spec.md`, spec PR or `02-approval.md` for this task. Gate 1 rests on the Product Owner's direct chat instructions in the parent T3 thread, which this session read there:

- 2026-12-24 04:51 UTC: "go ahead and create the Bicep files but don't deploy anything yet"
- 2026-12-24 04:59 UTC: "go ahead and make Redis optional and switch to West US 3"
- 2026-12-24 14:14 UTC: "go ahead and push and create a PR but don't deploy anything yet"
- 2026-12-24 15:17 UTC: "merge #128 when ready but don't deploy anything yet"

The diff stays inside those instructions. They also cover the hard-boundary content (provisioning templates, secret references, budgets) as files to merge. They do not authorize deployment, what-if, provisioning, migration, DNS edits or paid calls, and none was run.

The diff is over 400 changed lines (Q2). The reason in `01-codex-handoff.md` is accepted.

## Findings

| ID | Severity | Rule | File:line | Problem | Required fix |
| --- | --- | --- | --- | --- | --- |
| R1 | non-blocking | Q4 | infra/azure/README.md (step 2) | The role is not named. Migration 0002 grants table access only to `khondi_app`, so another name, or creating it after the migration, leaves the API without access. | Document the role name, grants and order. #132 |
| R2 | non-blocking | Q11 | docs/architecture/ADR-0001-azure-dev-prod.md | ADR still says West US 2 candidate, percentage alerts and a `costCenter` tag; the draft uses West US 3, $35/$50/$75 and always-warm replicas. The README states the region and alert change. | Update the ADR. #132 |
| R3 | non-blocking | Q9 | infra/azure/*.bicep | No CI build of the templates and no validation against Azure. | #132 |
| R4 | non-blocking | — | infra/azure/main.bicep | Public PostgreSQL endpoint with an IP allowlist; outbound addresses can change. Already stated in the README. | #132 |

Checked without a finding: Key Vault uses RBAC so the per-secret role assignments apply; each identity reads only its named secrets; the API ingress is internal; the migration job is manual and reads only its own secret; no secret value is committed; API and web environment variables satisfy the settings validators; queue diagnostics still require Redis; the worker is unchanged.

## QA results

| Suite | Command | Status | Evidence |
| --- | --- | --- | --- |
| Backend lint, format, types | CI `backend` | PASS | "All checks passed!", "48 files already formatted", "no issues found in 48 source files" |
| Backend unit + integration | CI `backend` | PASS | 211 passed, 9 deselected |
| Stack tests | CI `stack` | PASS | 9 passed, 211 deselected |
| Frontend lint, types, unit | CI `frontend` | PASS | 12 files, 116 tests passed |
| Playwright E2E | CI `e2e` | PASS | 4 passed and 138 passed |
| Hygiene and secrets | CI `diff-hygiene`, `secret-scan` | PASS | "no violations", "no leaks found" |
| Bicep build (local, Bicep 0.46.1) | `bicep build` per file, `build-params` with synthetic inputs, output discarded | PASS | exit 0 for all five templates and the parameter file |
| Local pytest | — | NOT RUN (`uv` not available in this checkout; CI covers it) | |
| Replay evals | — | NOT RUN (no estimate or prompt change) | |
| Azure what-if or deployment | — | NOT RUN (not authorized) | |

CI run: https://github.com/phuc-minu/Khondi/actions/runs/51602622621 (all nine required checks green on the reviewed SHA). No user-facing UI change, so no designer review. Codex wrote the code, so no Codex cross-check is needed.

## Acceptance criteria coverage
| # | Criterion | Verified how | Result |
| --- | --- | --- | --- |
| 1 | API starts and is ready without Redis; PostgreSQL still required | `test_api_without_redis` in CI | pass |
| 2 | Diagnostics require Redis | `test_redis_required_only_for_diagnostics` in CI | pass |
| 3 | Templates default to West US 3 and compile | diff and local build | pass |
| 4 | Nothing deployed by merging | `.github/workflows` read: quality gates and label sync only | pass |

## Next step
The merging Claude completes `04-merge-record.md`.
