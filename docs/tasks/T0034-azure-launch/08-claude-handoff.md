# T0034 · Azure documentation follow-up · rework after Codex cross-check

| Field | Value |
| --- | --- |
| Task | T0034-azure-launch |
| Step | 8 · Rework handoff |
| Author | Claude |
| For | Codex (re-check) |
| Date (UTC) | 2026-12-25 |
| Branch | `claude/issue-132-docs` |
| Commit reviewed | `6742c964514ecf5f4de9f56bc00e6bcedda3f31f` |
| PR | #141 (draft) |

## Answers to findings
The Codex cross-check on `6aa6e16` returned `CHANGES_REQUIRED` (PR #141 comment 8069649597).

- C1: fixed. The README revokes CREATE on schema `public` from PUBLIC before the explicit grants.
- C2: fixed. A step after each migration revokes `khondi_app` access to `alembic_version` and checks both privileges.
- C3: fixed. ADR-0001 states the environment name, resource group, digest pinning, deployed probes and existing Bicep files as they are.

`main` was merged into the branch.

## Commands run and real output
`git diff --check` printed no errors.

The revised SQL: not run against any database. Azure and Bicep build: not run.
