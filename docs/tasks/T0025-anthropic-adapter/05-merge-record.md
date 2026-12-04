# T0025 · Claude estimate adapter and model comparison · Merge record (Gate 2)

| Field | Value |
| --- | --- |
| Task | T0025-anthropic-adapter |
| Step | 05 · Claude merge gate for PR #109 |
| Merged by | Claude (architect, reviewer and merging session) |
| Date (UTC) | 2026-12-04 |
| PR | #109 |
| Reviewed head SHA | f5963c4475b4746d73edd8c1c356c84a595f88f9 |
| Issues | Refs #97, Refs #94 |

Only [evidence-only commits](../../merge-policy.md#evidence-only-commits) follow the reviewed SHA: the review file, this merge record and this task's `INDEX.md` row. `git diff --name-status f5963c4 <final head>`:

```text
M	docs/tasks/INDEX.md
A	docs/tasks/T0025-anthropic-adapter/04-claude-review-r1.md
A	docs/tasks/T0025-anthropic-adapter/05-merge-record.md
```

The `INDEX.md` change is the T0025 row only. The merge is pinned with `--match-head-commit` to the head that contains this file, after the diff above is re-run against it and every required check is green on it.

## Merge gate (docs/merge-policy.md)
| # | Item | Evidence | Holds |
| --- | --- | --- | --- |
| 1 | Approved scope unchanged | Spec v1, approved by the Product Owner's merge of spec PR #108 (`ef14b7e`); `02-approval.md` | yes |
| 2 | Independent Claude review `APPROVE_FOR_MERGE` on the reviewed SHA | `04-claude-review-r1.md` | yes |
| 3 | Claude Senior QA pass on the reviewed SHA | `04-claude-review-r1.md` (run 47356211226: 149 backend tests, 93.52% coverage; all jobs green) | yes |
| 4 | Senior Designer fidelity review (UI changes) | no UI change | n/a |
| 5 | Codex cross-check (Claude-authored code) | Codex wrote the code | n/a |
| 6 | All required checks green on the head SHA, branch up to date | checked on the final head immediately before merging; 0 commits behind `main` | yes |
| 7 | No open blocking finding; threads resolved | N1–N5 non-blocking follow-ups; no review threads open | yes |
| 8 | Hard boundary untouched, or Phil's approval linked | AI credential and paid calls approved by the merge of #108, limited to the owner-run comparison of at most $5; no call made; federation, Azure and deployment untouched | yes |
| 9 | PR body uses `Refs #N`, no closing keyword | PR #109 body | yes |

## After merge
Close #97 only after `e2e` passes on `main`, linking that run. Live estimates stay off (`ESTIMATE_PROVIDER=fixture`) until the owner runs the comparison, the report picks a model and N2 (peak input versus allowance) is checked.
