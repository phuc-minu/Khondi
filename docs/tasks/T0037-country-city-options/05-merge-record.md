# T0037 · Five city options for a country · Part A (API) · Merge record (Gate 2)

| Field | Value |
| --- | --- |
| Task | T0037-country-city-options |
| Step | 05 · Claude merge gate, Part A |
| Merged by | Claude (orchestrator session) |
| Date (UTC) | 2026-12-26 15:31 |
| PR | #150 |
| Reviewed head SHA | `ee854953f746bb0b95dbb8442e9fe70128d094a7` |
| Issues | Refs #94 |

The commit that adds this record is evidence-only. Against the reviewed SHA it contains:

```text
M	docs/tasks/INDEX.md
A	docs/tasks/T0037-country-city-options/04-claude-review-r1.md
A	docs/tasks/T0037-country-city-options/05-merge-record.md
```

`INDEX.md` changes only the T0037 row.

## Merge gate (docs/merge-policy.md)
| # | Item | Evidence | Holds |
| --- | --- | --- | --- |
| 1 | Approved scope unchanged | Spec v1, #149 | yes |
| 2 | Independent Claude review `APPROVE_FOR_MERGE` on the reviewed SHA | `04-claude-review-r1.md` | yes |
| 3 | Claude Senior QA pass on the reviewed SHA | Same file | yes, with item 6 |
| 4 | Senior Designer fidelity review (UI changes) | No UI change | n/a |
| 5 | Codex cross-check (Claude-authored code) | Codex wrote the code | n/a |
| 6 | All required checks green on the head SHA, branch up to date | Not claimed here. Checked immediately before merge | must be yes at merge |
| 7 | No open blocking finding; threads resolved | R1 is non-blocking and is checked by the approved live run. Threads checked immediately before merge | must be yes at merge |
| 8 | Hard boundary untouched, or Phil's approval linked | None touched. No paid call | yes |
| 9 | PR body uses `Refs #N`, no closing keyword | #150 | yes |

## After merge
Part B (web) starts. The live run waits for Part B. Epic #94 stays open.
