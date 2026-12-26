# T0034 · README database setup fixes · Claude → Codex cross-check

| Field | Value |
| --- | --- |
| Task | T0034-azure-launch |
| Step | 11 · Documentation follow-up handoff |
| Author | Claude |
| For | Codex (cross-check) and Claude review |
| Date (UTC) | 2026-12-25 |
| Branch | `claude/issue-132-psql` |
| Commit reviewed | `2d992371fec569c0a36d3a7245c3e0499165cabd` |
| PR | draft, opened after this file |

## What changed
Follow-ups R6 and R7 of #132, requested by the Product Owner in chat. Only `infra/azure/README.md` changed.

- R6: each `\password` command and `\connect` is in its own block, with an instruction to answer the prompts before pasting more.
- R7: both database connection strings end with `?sslmode=require`.

## Commands run and real output
`git diff --check` printed no errors.

The new blocks: not run in `psql`. Azure: not touched.

## Follow-ups (not in this PR)
#132 keeps R3, R4, R5 and R8.
