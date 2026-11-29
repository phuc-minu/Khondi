# T0022 · Protected budget estimate API (PR 1 of 2) · Merge record (Gate 2)

| Field | Value |
| --- | --- |
| Task | T0022-estimate-api |
| Step | 06 · Claude merge gate for PR #104 |
| Merged by | Claude (architect, reviewer and merging session) |
| Date (UTC) | 2026-11-29 |
| PR | #104 |
| Reviewed head SHA | 9b5a1eaee85372a224d2e2dc1f26fde44fa45912 |
| Issues | Refs #98, Refs #94 |

Only [evidence-only commits](../../merge-policy.md#evidence-only-commits) follow the reviewed SHA: the review file, this merge record and this task's `INDEX.md` row. `git diff --name-status 9b5a1ea <final head>`:

```text
M	docs/tasks/INDEX.md
A	docs/tasks/T0022-estimate-api/05-claude-review-r1.md
A	docs/tasks/T0022-estimate-api/06-merge-record.md
```

The `INDEX.md` change is the T0022 row only. The merge is pinned with `--match-head-commit` to the head that contains this file, after the diff above is re-run against it and every required check is green on it.

## Merge gate (docs/merge-policy.md)
| # | Item | Evidence | Holds |
| --- | --- | --- | --- |
| 1 | Approved scope unchanged | Spec v1 under ADR-0002 v2 (owner merge of #100) and the owner's 2026-11-29 instruction (`02-approval.md`); spend reservation split to PR #105 as the spec allows | yes |
| 2 | Independent Claude review `APPROVE_FOR_MERGE` on the reviewed SHA | `05-claude-review-r1.md` | yes |
| 3 | Claude Senior QA pass on the reviewed SHA | `05-claude-review-r1.md` (CI run 46294141327: 118 passed, 94.93% coverage) | yes |
| 4 | Senior Designer fidelity review (UI changes) | no UI change | n/a |
| 5 | Codex cross-check (Claude-authored code) | Codex wrote the code; Claude's only commit is a merge of `main` touching the index row | n/a |
| 6 | All required checks green on the head SHA, branch up to date | checked on the final head immediately before merging; 0 commits behind `main` | yes |
| 7 | No open blocking finding; threads resolved | N1, N2 non-blocking follow-ups | yes |
| 8 | Hard boundary untouched, or Phil's approval linked | Authentication code is covered by ADR-0002 v2, approved by the owner's merge of #100 and his instruction to start T0022. No credential, account, paid call or deployment; the endpoint stays disabled until O1 keys exist. | yes |
| 9 | PR body uses `Refs #N`, no closing keyword | PR #104 body | yes |

## After merge
#98 stays open until PR #105 (spend reservation) also merges and `e2e` passes on `main`.
