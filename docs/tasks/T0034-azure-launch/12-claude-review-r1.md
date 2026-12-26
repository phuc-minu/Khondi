# T0034 · README database setup fixes · Claude review and QA · round 1

| Field | Value |
| --- | --- |
| Task | T0034-azure-launch |
| Step | 12 · Code review and QA, round 1 |
| Author | Claude (code reviewer and senior QA) |
| For | The merging Claude |
| Date (UTC) | 2026-12-25 16:16 |
| PR | #144 |
| Commit reviewed | `37e1794473e5e9344a2b96bd256ffe122f402102` |
| Responds to | `11-claude-handoff.md` |
| Verdict | `APPROVE_FOR_MERGE` |

## Summary
R6 and R7 of #132 are fixed. The new blocks work when pasted one at a time into interactive `psql`, and `?sslmode=require` gives verified TLS for the migration job, the API engine and `/readyz`. No blocking finding, but the branch is 1 commit behind `origin/main`, so it cannot merge at this SHA (gate item 6).

## Findings

| ID | Severity | Rule | File:line | Problem | Required fix |
| --- | --- | --- | --- | --- | --- |
| R1 | non-blocking | Q10 | `infra/azure/README.md:66` | "Ignores other `sslmode` values" is true for the migration job and the API engine, but not for `/readyz`. `check_postgres` (`backend/khondi_api/main.py:126`) passes the whole URL to `asyncpg.connect`, which obeys it: `disable` connects without TLS and `verify-full` fails on a missing `root.crt`. The instruction to use `require` is correct. | Reword, for example: "Use exactly `require`: it is the only value for which every database connection verifies the server certificate." |
| R2 | non-blocking (present before this PR) | Q6 | `infra/azure/README.md:47-64` | If the password is mistyped at `\connect`, interactive `psql` prints `Previous connection kept` and stays connected as the administrator. Pasting the last block then sets default privileges for the administrator, not for `khondi_migrate`. | Say to check that `psql` reports `You are now connected ... as user "khondi_migrate"` before pasting the last block. |
| R3 | non-blocking | Q10 | `docs/tasks/INDEX.md:40`, PR body | The T0034 row does not mention this follow-up (AGENTS.md asks for INDEX to be kept current with handoffs). The PR body still says the Codex cross-check and Claude review are pending. | Update the row in the merge record commit and refresh the PR body. |

## Code review checklist
- [x] Matches the requested scope (R6 and R7 of #132); no spec exists (Q1)
- [x] Diff is small and focused: 2 files, +47/-3 (Q2, Q3)
- [x] No TODOs, stubs, placeholders or fake data (Q4)
- [x] No dead or speculative code (Q5)
- [x] Errors: no code changed; see R2 for the manual steps (Q6)
- [x] Inputs: not applicable (Q7)
- [x] Typing: not applicable (Q8)
- [x] No behavior change in code, so no new test needed (Q9)
- [x] Handoff claims are limited to `git diff --check` and "not run" statements (Q10); see R1 and R3
- [x] Existing patterns: README structure kept (Q11)
- [x] No new dependencies (Q12)
- [x] No filler (Q13)
- [x] Logging: not applicable (Q14)
- [x] No secrets or personal data in the diff or commit messages (Q15)
- [x] No CI or lint settings touched (Q16)
- [x] Architecture: no code or ADR change

## QA results
Run on the commit above.

| Suite | Command | Status | Evidence |
| --- | --- | --- | --- |
| Whitespace | `git diff --check origin/main...HEAD` | PASS | exit 0 |
| Diff hygiene | `python scripts/check_diff_hygiene.py origin/main` | PASS | `Diff hygiene: no violations.` |
| README blocks in interactive `psql` | disposable PostgreSQL 16.16 | PASS | below |
| `sslmode` behavior, API and migration job | disposable TLS server | PASS (see R1) | below |
| Windows `psql` | | NOT RUN (no `psql` on this machine) | Linux `psql` 16.16 only |
| Backend, frontend, replay evals, Playwright locally | | NOT RUN (docs-only change) | covered by CI below |
| CI on the PR, this SHA | [run](https://github.com/phuc-minu/Khondi/actions/runs/51808403075) | PASS | detect, diff-hygiene, repo-tooling, secret-scan, backend, frontend, images, e2e, stack: all `SUCCESS` |
| Azure: TLS, certificate chain, Flexible Server permissions, deployment | | NOT RUN (no Azure access authorized) | |

### Paste test (R6)
Each of the six `sql` blocks was taken from the README at this SHA and written to a pseudo-terminal (`script`) in one burst, followed by the password answers. The administrator was a non-superuser with `CREATEROLE` that owned the database and schema `public`. This is not Azure. `psql` connected over TCP with password login and TLS.

```
khondi=> \password khondi_migrate
Enter new password for user "khondi_migrate":
Enter it again:
khondi=> \password khondi_app
...
khondi=> \connect khondi khondi_migrate
Password for user khondi_migrate:
You are now connected to database "khondi" as user "khondi_migrate".
 khondi_migrate | public | sequence | khondi_app=rU/khondi_migrate
 khondi_migrate | public | table    | khondi_app=arwd/khondi_migrate
```
Both roles had a password afterwards and every `GRANT`/`REVOKE` reported success.

Control: pasting `\password` together with a following `GRANT` in one burst reproduced `Passwords didn't match.`, with no password set and no grant to that role.

Mistyped password at `\connect` (R2):
```
FATAL:  password authentication failed for user "khondi_migrate"
Previous connection kept
khondi=> select current_user;
 khondiadmin
```

### TLS test (R7)
A test CA signed a certificate for the database host name. The code at this SHA was mounted into the local `khondi-api` image (asyncpg 0.30.0). "Trusted" means `SSL_CERT_FILE` pointed at the test CA.

| URL query | Server | API engine | `/readyz` connection |
| --- | --- | --- | --- |
| `?sslmode=require` | trusted CA, right name | TLS | TLS |
| `?sslmode=require` | unknown CA, or wrong name | rejected | rejected |
| none | unknown CA | TLS, not verified | TLS, not verified |
| `?sslmode=verify-full` | unknown CA | TLS, not verified | fails: no `root.crt` |
| `?sslmode=disable` | any | TLS, not verified | **no TLS** |

The migration job (`python -m khondi_api.migrate` as `khondi_migrate`, `?sslmode=require`) exited 0 with the trusted CA and reached `0003_anywhere_claims`; with an unknown CA it failed with `SSLCertVerificationError`. The containers and network were removed after testing.

## Merge gate items
- [x] Reviewer session did not write this code; Codex cross-check reported PASS on this SHA (PR comment)
- [x] Not a UI change
- [x] Nothing on the hard boundary: documentation only, no resource, deployment or secret
- [x] PR body uses `Refs #132`; no closing keyword in the body or commit messages
- [ ] Branch up to date with `main`: **no**, 1 commit behind (`bf0c46e`, docs under `docs/tasks/` only)

## Acceptance criteria coverage

| # | Criterion | Verified how | Result |
| --- | --- | --- | --- |
| 1 | #132 R6: following the README in interactive `psql` sets both passwords and runs every grant | paste test and control | pass |
| 2 | #132 R7: README states that both connection strings need `?sslmode=require` | diff review and TLS test | pass (R1 is a wording error in the reason given) |

## Next step
`APPROVE_FOR_MERGE` on `37e1794473e5e9344a2b96bd256ffe122f402102`. Before merging:

1. Fix R1 to R3 or link a follow-up for each (a comment on #132 is enough for R1 and R2).
2. Bring the branch up to date with `main`. Under [evidence-only commits](../../merge-policy.md#evidence-only-commits), a merge or rebase from `main`, or a README edit, voids this verdict and the Codex one, so review, QA and the cross-check must run again on the new SHA.

Keep #132 open after merge, because R3, R4, R5 and R8 remain.
