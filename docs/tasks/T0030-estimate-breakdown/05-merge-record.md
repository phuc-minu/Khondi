# T0030 · Merge record (Gate 2)

| Field | Value |
| --- | --- |
| Review | [04-claude-review-r1.md](04-claude-review-r1.md) |
| Merged by | Claude (architect, reviewer and merging session) |
| Date (UTC) | 2026-12-24 |
| PR | #120 |
| Reviewed head SHA | 9bc17f85b93cb1599914fb73e5f36fc3bd25a70c |
| Issues | Refs #94 |

Only evidence-only commits follow the reviewed SHA: the review, this file and the T0030 row in `INDEX.md`.

| # | Item | Evidence | Holds |
| --- | --- | --- | --- |
| 1 | Approved scope unchanged | Spec v1, approved by Phil's merge of #118 (`17bcf83`); `02-approval.md` | yes |
| 2 | Claude review `APPROVE_FOR_MERGE` | `04-claude-review-r1.md` | yes |
| 3 | Senior QA | same file; run 51493272851, nine checks green | yes |
| 4 | Designer review | disclosure rows inside the existing table, no new visual language | n/a |
| 5 | Codex cross-check | Codex wrote the code | n/a |
| 6 | Required checks green, branch up to date | checked on the final head immediately before merging | yes |
| 7 | No blocking finding; threads resolved | R1, R2 non-blocking; no review threads | yes |
| 8 | Hard boundary | no key, no paid call, no deployment | yes |
| 9 | `Refs #N`, no closing keyword | PR #120 body | yes |

## After merge
Claude runs the Scope 6 comparison re-run (at most $2.00, approved by #118) with a runner that covers non-New-Orleans cases, and saves the report here. If `gpt-6-luna` fails the criteria, the model choice returns to Phil. T0031 starts after that.
