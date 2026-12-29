# T0036 · Private database network · Claude review and QA, round 1

| Field | Value |
| --- | --- |
| Task | T0036-private-database |
| Step | 4 · Review and QA |
| Author | Claude (separate reviewer session); recorded by the implementer from its report |
| Date (UTC) | 2026-12-26 |
| PR | #151 |
| Commit reviewed | `4242a9f1003d7ecd28e6c9791e389c51c2e2ecd1` |
| Verdict | `CHANGES_REQUIRED` |

## Findings
- **R1 (blocking, high):** `database-setup.sh` used `$$` quoting. Container Apps follows Kubernetes expansion and turns `$$` into `$` in a job's command, so both jobs would fail. Reproduced by applying that replacement and running on PostgreSQL 16: `syntax error at or near "$"`. Not reproduced on Azure. See microsoft/azure-container-apps#1540.
- **R2 (blocking, medium):** Azure adds a `Microsoft.Storage` service endpoint to the database subnet for backup uploads. The inline subnet did not declare it, so a redeployment could remove it. From documentation; not reproduced.
- **R3 (non-blocking):** the README's digest command returns `sha256:<hex>`, and there was no command to start a job or check its result.
- **R4 (non-blocking):** a `$$` in a secret value is also rewritten.

## QA
- Bicep 0.46.1: five files and the parameter file (synthetic values) built, exit 0.
- `ruff`, `ruff format --check`, `mypy --strict`: passed. `pytest -q scripts/tests`: 57 passed. Diff hygiene: no violations.
- `gh pr checks 151`: all nine checks passed on this commit.
- Script on disposable PostgreSQL 16.16: wrong password, bad mode, empty password, verify before migrations and admin without grant rights each failed loudly. No plaintext password in the server log.
- TLS with a throwaway CA: untrusted CA and wrong host name rejected; trusted CA connected.
- Real migrations: `roles` twice, migrate, `verify` twice, all succeeded.

Not tested: anything in Azure.

Acceptance criteria 1–3 and 5–8 passed; 4 passed locally but would fail in Azure (R1).
