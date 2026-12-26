# T0035 · Show affordable places first · Merge record (Gate 2)

| Field | Value |
| --- | --- |
| Task | T0035-affordable-first |
| Step | 08 · Claude merge gate |
| Merged by | Claude (orchestrator session) |
| Date (UTC) | 2026-12-25 18:36 |
| PR | #148 |
| Reviewed head SHA | `9a730b9039bb80ca3c16bb7a755955faaae93098` |
| Issues | Refs #94 |

This replaces `05-merge-record.md`, which was voided when CI failed in round 1.

The commit that adds this record is evidence-only. Against the reviewed SHA it contains:

```text
M	docs/tasks/INDEX.md
A	docs/tasks/T0035-affordable-first/07-claude-review-r2.md
A	docs/tasks/T0035-affordable-first/08-merge-record.md
```

`INDEX.md` changes only the T0035 row.

## Merge gate (docs/merge-policy.md)
| # | Item | Evidence | Holds |
| --- | --- | --- | --- |
| 1 | Approved scope unchanged | Spec v1, #143 | yes |
| 2 | Independent Claude review `APPROVE_FOR_MERGE` on the reviewed SHA | `07-claude-review-r2.md` | yes |
| 3 | Claude Senior QA pass on the reviewed SHA | Same file | yes, with item 6 |
| 4 | Senior Designer fidelity review (UI changes) | No markup, styling or wording change | n/a |
| 5 | Codex cross-check (Claude-authored code) | Codex wrote the code | n/a |
| 6 | All required checks green on the head SHA, branch up to date | Not claimed here. Checked immediately before merge | must be yes at merge |
| 7 | No open blocking finding; threads resolved | R2 and R3 fixed. No review threads at review time; checked again before merge | must be yes at merge |
| 8 | Hard boundary untouched, or Phil's approval linked | None touched | yes |
| 9 | PR body uses `Refs #N`, no closing keyword | #148 | yes |

## After merge
Claude rebuilds the local stack. Epic #94 stays open.
