# T0022 · Monthly spend reservation (PR 2 of 2) · Merge record (Gate 2)

| Field | Value |
| --- | --- |
| Task | T0022-estimate-api |
| Step | 12 · Claude merge gate for PR #105 |
| Merged by | Claude (architect, reviewer and merging session) |
| Date (UTC) | 2026-11-29 |
| PR | #105 |
| Reviewed head SHA | d96d7373bc78543321718e10c9b709988dca144d |
| Issues | Refs #98, Refs #94 |

Only [evidence-only commits](../../merge-policy.md#evidence-only-commits) follow the reviewed SHA: the review file, this merge record and this task's `INDEX.md` row. `git diff --name-status d96d737 <final head>`:

```text
M	docs/tasks/INDEX.md
A	docs/tasks/T0022-estimate-api/11-claude-review-pr105-r1.md
A	docs/tasks/T0022-estimate-api/12-merge-record.md
```

The `INDEX.md` change is the T0022 row only. The merge is pinned with `--match-head-commit` to the head that contains this file, after the diff above is re-run against it and every required check is green on it.

## Merge gate (docs/merge-policy.md)
| # | Item | Evidence | Holds |
| --- | --- | --- | --- |
| 1 | Approved scope unchanged | T0022 spec v1 Scope 5.3–5.4 and criterion 6, split from #104 as the spec allows | yes |
| 2 | Independent Claude review `APPROVE_FOR_MERGE` on the reviewed SHA | `11-claude-review-pr105-r1.md` | yes |
| 3 | Claude Senior QA pass on the reviewed SHA | `11-claude-review-pr105-r1.md` (CI run 46297480104: 121 passed, 94.86% coverage) | yes |
| 4 | Senior Designer fidelity review (UI changes) | no UI change | n/a |
| 5 | Codex cross-check (Claude-authored code) | Codex wrote the code; Claude's merge of `main` changes no code (verified byte-identical) | n/a |
| 6 | All required checks green on the head SHA, branch up to date | checked on the final head immediately before merging; 0 commits behind `main` | yes |
| 7 | No open blocking finding; threads resolved | N3 (for T0025) and N4 non-blocking; no review threads open | yes |
| 8 | Hard boundary untouched, or Phil's approval linked | Covered by ADR-0002 v2 as in `10-merge-record.md`; no credential, paid call or deployment; prices default to 0 | yes |
| 9 | PR body uses `Refs #N`, no closing keyword | PR #105 body | yes |

## After merge
Close #98 only after the `e2e` job passes on `main` for the merge commit, linking that run.
