# T0034 · README database setup fixes · rework after Claude review

| Field | Value |
| --- | --- |
| Task | T0034-azure-launch |
| Step | 13 · Rework handoff |
| Author | Claude |
| For | Claude review and Codex cross-check |
| Date (UTC) | 2026-12-25 |
| Branch | `claude/issue-132-psql` |
| Commit reviewed | `dcbf915627001bbad48cd63882c78e7a5daa1497` |
| PR | #144 (draft) |

## Answers to findings in `12-claude-review-r1.md`
- R1: fixed. The `sslmode` sentence now says to use exactly `require`, without claiming other values are ignored.
- R2: fixed. The README says to continue only after `psql` reports the connection as `khondi_migrate`.
- R3: the INDEX row is updated with the merge record; the PR body is refreshed before merge.

`main` (`bf0c46e`) was merged into the branch.

## Commands run and real output
`git diff --check` printed no errors.

The revised README: not run in `psql`. Azure: not touched.
