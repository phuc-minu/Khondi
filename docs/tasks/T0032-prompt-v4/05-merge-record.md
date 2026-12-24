# T0032 · Estimates must not anchor to the budget (prompt v4) · Merge record (Gate 2)

| Field | Value |
| --- | --- |
| Task | T0032-prompt-v4 |
| Step | 5 · Claude merge gate |
| Merged by | Claude (merging session, separate from the Codex author) |
| Date (UTC) | 2026-12-24 05:03 |
| PR | #126 |
| Reviewed head SHA | c922a4434716a4aa302c2bd547eb63928d801dbf |
| Issues | Refs #94; follow-up [#127](https://github.com/phuc-minu/Khondi/issues/127) (review finding R1, filed as F1) |

The owner authorized the merge of #126 when the gate holds. This record is written before the merge and does not state the result of any check that had not finished when it was written. The merging Claude confirms row 6 on the final head, and the carry-over below on that same head, before running `gh pr merge`.

Carry-over from the reviewed SHA to the head that carried the review (`8c819254b26d92ca57f4e9499e6f155523358af3`):

```text
$ git diff --name-status c922a4434716a4aa302c2bd547eb63928d801dbf 8c819254b26d92ca57f4e9499e6f155523358af3
M	docs/tasks/INDEX.md
A	docs/tasks/T0032-prompt-v4/04-claude-review-r1.md
```

`git diff <reviewed> <head> -- docs/tasks/INDEX.md` changes one line, the T0032 row. This record adds one new file in this task's folder and the same row again, so it is also evidence-only. No code, test, config or other task's file changed after `c922a44`.

## Merge gate (docs/merge-policy.md)
| # | Item | Evidence | Holds |
| --- | --- | --- | --- |
| 1 | Approved scope unchanged | Spec v1 approved by Phil's merge of [#124](https://github.com/phuc-minu/Khondi/pull/124); diff is `prompt.py` text, version and tests only, see `04-claude-review-r1.md` | yes |
| 2 | Independent Claude review `APPROVE_FOR_MERGE` on the reviewed SHA | `04-claude-review-r1.md` | yes |
| 3 | Claude Senior QA pass on the reviewed SHA | Same file; all nine required checks were `success` on `c922a44` in [run 51512447310](https://github.com/phuc-minu/Khondi/actions/runs/51512447310); local lint, format and types passed | yes |
| 4 | Senior Designer fidelity review (UI changes) | Not a UI change | n/a |
| 5 | Codex cross-check (Claude-authored code) | Codex wrote the code | n/a |
| 6 | All required checks green on the head SHA, branch up to date | Not claimed here. Checks on the final head are verified by the merging Claude immediately before merge. `main` is at `7d3c41a`, already contained in the branch | pending at writing; must be yes at merge |
| 7 | No open blocking finding; threads resolved | R1–R4 in the review are non-blocking; R1 is tracked in [#127](https://github.com/phuc-minu/Khondi/issues/127). The PR had no review comments or threads when checked | yes, re-check at merge |
| 8 | Hard boundary untouched, or Phil's approval linked | None touched in the diff. The later paid re-run is covered by the $2.00 approval in spec v1 and is not started by this merge | yes |
| 9 | PR body uses `Refs #N`, no closing keyword | [#126](https://github.com/phuc-minu/Khondi/pull/126) body says `Refs #94` | yes |

Merge only if every row says yes or n/a: `gh pr merge 126 --squash --match-head-commit <head-sha>`.

## After merge
Issues are closed only after the `e2e` job passes on `main` for the merge commit. Epic #94 stays open. #127 stays open until its fix lands. The comparison re-run in spec scope 3 happens after the merge, within the $2.00 cap, and is not part of this record.
