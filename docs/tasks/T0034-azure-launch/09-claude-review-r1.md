# T0034 · Azure documentation follow-up · Claude review and QA · round 1

| Field | Value |
| --- | --- |
| Task | T0034-azure-launch |
| Step | 09 · Code review and QA, round 1 |
| Author | Claude (code reviewer and senior QA) |
| For | The merging Claude |
| Date (UTC) | 2026-12-25 15:28 |
| PR | #141 |
| Commit reviewed | `4a7a7ae1eee89e38c8ca8ff55ab3ffa6b9ac6257` |
| Responds to | `08-claude-handoff.md` |
| Verdict | `APPROVE_FOR_MERGE` |

## Summary
R1 and R2 of #132 are fixed. The README SQL and the current Alembic chain ran end to end on a disposable PostgreSQL 16.16, and the ADR edits agree with the Bicep. No blocking finding. Four non-blocking findings need a fix or a linked follow-up before merge (merge gate item 7).

## Findings

| ID | Severity | Rule | File:line | Problem | Required fix |
| --- | --- | --- | --- | --- | --- |
| R1 | non-blocking | Q4 | `infra/azure/README.md:27-36` | Pasting the whole SQL block into interactive `psql` does not work. `\password` consumes the pasted lines: the result is `Passwords didn't match.`, the roles get no password, and the four `GRANT`/`REVOKE` statements after it never run and are not reported. Seen on Linux `psql` 16.16 under a pseudo-terminal. Windows `psql` not tested. A later migration or the post-migration check would expose it. | Put the two `\password` commands in their own block, or say to run the lines one at a time. |
| R2 | non-blocking | Q11 | `infra/azure/README.md:46` | The connection strings have no stated TLS parameter, while step 2 asks for TLS-verified access. `backend/khondi_api/connections.py:13` turns on verified TLS only for `sslmode=require`, and `db.py` strips `sslmode`, so `sslmode=verify-full` would be dropped silently. | State that both strings need `?sslmode=require`. |
| R3 | non-blocking | Q1 | `docs/architecture/ADR-0001-azure-dev-prod.md:45` | "Tags include ..." reads as covering every resource. Only `main.bicep` sets tags; the apps, job and identities in `workloads.bicep` and `identity.bicep` set none. | Say the tags are on the foundation resources, or tag the workloads in a later task. |
| R4 | non-blocking | Q10 | `docs/tasks/INDEX.md:40`, PR body | The T0034 row does not mention this follow-up (AGENTS.md asks for INDEX to be updated with handoffs). The PR body still says the Codex cross-check is pending and "No task folder". | Update the row in the merge record commit and refresh the PR body. |

## Code review checklist
- [x] Matches the requested scope (R1 and R2 of #132); no spec exists (Q1)
- [x] Diff is small and focused: 4 files, +114/-14 (Q2, Q3)
- [x] No TODOs, stubs, placeholders or fake data (Q4); R1 is a usability defect in the instructions
- [x] No dead or speculative code (Q5)
- [x] Errors: not applicable, no code (Q6)
- [x] Inputs: not applicable (Q7)
- [x] Typing: not applicable (Q8)
- [x] No behavior change in code, so no new test needed (Q9)
- [x] Handoff claims are limited to `git diff --check` and "not run" statements (Q10); see R4
- [x] Mirrors `infra/postgres/init/10-app-role.sh`, with a documented extra revoke (Q11)
- [x] No new dependencies (Q12)
- [x] No filler (Q13)
- [x] Logging: not applicable (Q14)
- [x] No secrets or personal data in the diff (Q15)
- [x] No CI or lint settings touched (Q16)
- [x] ADR stays `Proposed`; wording matches the templates apart from R3

## Claims verified

- Migrations 0002 and 0003 grant only to `khondi_app`, inside `IF EXISTS`, so a missing role is skipped without an error.
- ADR against Bicep: West US 3; environment `khondi-single` by default; resource-group scope; images pinned by digest; API ingress internal; readiness `/readyz` and `/api/healthz`; min and max replicas 1 for web and API; budgets 35, 50 and 75 at 100% actual cost; 7-day backups; no database stop/start schedule.
- Both README anchors resolve.
- Still open and tracked in #132: R3 (CI Bicep checks, which the ADR's PR workflow line still lists), R4 (the database has a public endpoint with an allowlist) and R5 (`REPORT_SIGNING_KEY`, also absent from the README secret list).

## QA results
Run on the commit above.

| Suite | Command | Status | Evidence |
| --- | --- | --- | --- |
| Whitespace | `git diff --check origin/main...HEAD` | PASS | `diff-check exit 0` |
| Diff hygiene | `python scripts/check_diff_hygiene.py origin/main` | PASS | `Diff hygiene: no violations.` |
| Bicep compile (files unchanged) | `bicep build <file> --stdout`, CLI 0.46.1, local only | PASS | all 5 `.bicep` files `exit 0` |
| README anchors | local slug check | PASS | both `True` |
| README SQL and migrations | disposable PostgreSQL 16.16 | PASS | below |
| Pasting block 1 at once | same, under `script` | FAIL (R1) | below |
| Repo tooling tests | `python -m pytest -q scripts/tests` | NOT RUN locally (`No module named pytest`) | CI `repo-tooling` passed |
| Backend, frontend, replay evals, Playwright locally | | NOT RUN (docs-only change) | covered by CI below |
| CI on the PR, this SHA | [run](https://github.com/phuc-minu/Khondi/actions/runs/51805717697) | PASS | detect, diff-hygiene, repo-tooling, secret-scan, backend, frontend, images, e2e, stack: all `SUCCESS` |
| Azure: Flexible Server permissions, what-if, deployment | | NOT RUN (no Azure access authorized) | |

### Database test
Setup: `postgres:16` container; `khondiadmin` with `CREATEROLE CREATEDB` and member of a stand-in `azure_pg_admin`, which owns schema `public`; `CREATE` on `public` granted to `PUBLIC` as the worst case. This imitates Azure and is not Azure.

README blocks 1 and 2 ran verbatim with `ON_ERROR_STOP=1`; test passwords were fed to the `\password` prompts on stdin (`exit 0`). `python -m khondi_api.migrate` then ran this commit's migrations (mounted into the local `khondi-api` image) as `khondi_migrate` with password login.

```
migrate exit 0
--- before post step
UPDATE alembic_version SET version_num = version_num
UPDATE 1
--- post step
REVOKE
 has_schema_privilege | has_table_privilege
----------------------+---------------------
 f                    | f
--- after
SELECT version_num FROM alembic_version
ERROR:  permission denied for table alembic_version
CREATE TABLE x (i int)
ERROR:  permission denied for schema public
--- rerun migrate
migrate exit 0
 has_table_privilege
---------------------
 f
```

As `khondi_app`, `SELECT`, `INSERT`, `UPDATE` and `DELETE` privileges were all `t` on `estimate_usage`, `estimate_inflight`, `estimate_spend`, `estimate_reservation` and `anywhere_claim`.

### Paste test (R1)
```
khondi=> \password paste2_migrate
Enter new password for user "paste2_migrate":
Enter it again:
Passwords didn't match.
khondi=> \q
    rolname     | pw | c | u
 paste2_app     | f  | f | t
 paste2_migrate | f  | f | t
```
The schema ACL listed no grant to either `paste2_` role. The containers and network were removed after testing.

## Merge gate items
- [x] Reviewer session did not write this code; Codex cross-check passed on this SHA (PR comment 8069703505)
- [x] Not a UI change
- [x] No resource, deployment or secret in the diff. The Product Owner's approval of the ADR edits at this SHA is recorded in PR comment 8069834076
- [x] PR body uses `Refs #132`; no closing keyword in the body or commit messages
- [x] Branch is 0 commits behind `origin/main` (`d4771fb`) at review time
- Note for item 1: there is no spec PR. The basis is the Product Owner's chat request and the comment above.

## Acceptance criteria coverage

| # | Criterion | Verified how | Result |
| --- | --- | --- | --- |
| 1 | #132 R1: README requires `khondi_app`, its schema grants and default privileges before the migration job | diff review and database test | pass |
| 2 | #132 R2: ADR matches the Bicep on region, alerts, replicas and tags (no `costCenter`) | comparison with `infra/azure/*.bicep` | pass (R3 is a wording gap) |

## Next step
`APPROVE_FOR_MERGE` on `4a7a7ae1eee89e38c8ca8ff55ab3ffa6b9ac6257`. Before merging, the merging Claude fixes R1 to R4 or links a follow-up for each (a comment on #132 is enough for R1 to R3), then writes the merge record. Changing `README.md` or the ADR voids this verdict and the Codex one, so follow-up is the shorter path. Keep #132 open after merge, because R3 to R5 of that issue remain.
