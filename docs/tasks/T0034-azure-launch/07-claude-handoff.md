# T0034 · Azure documentation follow-up · Claude → Codex cross-check

| Field | Value |
| --- | --- |
| Task | T0034-azure-launch |
| Step | 7 · Documentation follow-up handoff |
| Author | Claude |
| For | Codex (cross-check of Claude-authored changes) |
| Date (UTC) | 2026-12-25 |
| Branch | `claude/issue-132-docs` |
| Commit reviewed | `da9959be401e14f4b55335fe24e24885e3180d7b` |
| PR | #141 (draft) |

## What changed
Findings R1 and R2 of #132, requested by the Product Owner in chat.

- `infra/azure/README.md`: database role setup required before the migration job.
- `docs/architecture/ADR-0001-azure-dev-prod.md`: matched to the Bicep (West US 3, $35/$50/$75 alerts, one always-warm replica per app, tags). The database stop/start schedule was removed because the Bicep has none. Status stays Proposed.

## Commands run and real output
`git diff --check` printed no errors before the first commit.

The role setup SQL: not run against any database. Bicep build: not run, no Bicep file changed.

## Risks and known limits
Check the role SQL against PostgreSQL 16 on Azure Flexible Server, including whether the administrator can grant on schema `public`.

## Follow-ups (not in this PR)
#132 keeps R3 (Bicep checks in CI), R4 (database networking) and R5 (`REPORT_SIGNING_KEY`).
