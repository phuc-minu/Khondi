# T0036 · Private database network · Codex cross-check, round 1

| Field | Value |
| --- | --- |
| Task | T0036-private-database |
| Step | 5 · Cross-check |
| Author | Codex; recorded by the implementer from its report |
| Date (UTC) | 2026-12-26 |
| PR | #151 |
| Commit reviewed | `4242a9f1003d7ecd28e6c9791e389c51c2e2ecd1` |
| Verdict | `FAIL` |

## Findings
- **C1 (high):** `khondi_app` kept the default `PUBLIC` right to create temporary tables. Reproduced after `verify` reported success.
- **C2 (medium):** `verify` missed column grants on `alembic_version`. Reproduced with `GRANT SELECT (v) ... TO PUBLIC`.
- **C3 (medium):** `db-verify` shared an identity that could read the administrator and application passwords.
- Unconfirmed risk: the platform may rewrite `$$` in the job command (same as R1).

## Checks
Bicep and parameter builds exit 0; compiled dependencies inspected; script probes on disposable PostgreSQL 16. pytest was not available to the reviewer. No Azure commands.
