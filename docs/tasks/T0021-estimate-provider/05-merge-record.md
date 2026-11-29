# T0021 · Estimate provider port and fixture adapter · Merge record (Gate 2)

| Field | Value |
| --- | --- |
| Task | T0021-estimate-provider |
| Step | 05 · Claude merge gate |
| Merged by | Claude (architect, reviewer and merging session) |
| Date (UTC) | 2026-11-29 |
| PR | #103 |
| Reviewed head SHA | 203cfcbae9dd9d8a177d935485b8be56631ec947 |
| Issues | Refs #97, Refs #94 |

Only [evidence-only commits](../../merge-policy.md#evidence-only-commits) follow the reviewed SHA: the review file, this merge record and this task's `INDEX.md` row. `git diff --name-status 203cfcb <final head>`:

```text
M	docs/tasks/INDEX.md
A	docs/tasks/T0021-estimate-provider/04-claude-review-r1.md
A	docs/tasks/T0021-estimate-provider/05-merge-record.md
```

The `INDEX.md` change is the T0021 row only. The merge is pinned with `--match-head-commit` to the head that contains this file, after the diff above is re-run against it and every required check is green on it.

## Merge gate (docs/merge-policy.md)
| # | Item | Evidence | Holds |
| --- | --- | --- | --- |
| 1 | Approved scope unchanged | Spec v1 under ADR-0002 v2 (owner merge of #100, `d4c312b`) and the owner's 2026-11-29 instruction to start T0021 (`02-approval.md`) | yes |
| 2 | Independent Claude review `APPROVE_FOR_MERGE` on the reviewed SHA | `04-claude-review-r1.md` | yes |
| 3 | Claude Senior QA pass on the reviewed SHA | `04-claude-review-r1.md` (CI run 46290692890: 105 passed, 94.08% coverage) | yes |
| 4 | Senior Designer fidelity review (UI changes) | no UI change | n/a |
| 5 | Codex cross-check (Claude-authored code) | Codex wrote the code | n/a |
| 6 | All required checks green on the head SHA, branch up to date | checked on the final head immediately before merging; 0 commits behind `main` | yes |
| 7 | No open blocking finding; threads resolved | no findings | yes |
| 8 | Hard boundary untouched, or Phil's approval linked | none touched (no credential, account, paid call or personal data) | yes |
| 9 | PR body uses `Refs #N`, no closing keyword | PR #103 body | yes |

## After merge
Issues are closed only after the `e2e` job passes on `main` for the merge commit. #97 stays open until the vendor adapter (T0025) also lands, because the issue covers calling the selected AI API; this PR delivers its port and fixture part.
