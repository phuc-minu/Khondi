# T0023 · Clerk sign-in · Merge record (Gate 2)

| Field | Value |
| --- | --- |
| Task | T0023-clerk-sign-in |
| Step | 09 · Claude merge gate for PR #106 |
| Merged by | Claude (architect, reviewer and merging session) |
| Date (UTC) | 2026-12-03 |
| PR | #106 |
| Reviewed head SHA | 07a15ba8febb739fded3409994c60d840b22981d |
| Issues | Refs #93, Refs #94 |

Only [evidence-only commits](../../merge-policy.md#evidence-only-commits) follow the reviewed SHA: the round 2 review, this merge record and this task's `INDEX.md` row. `git diff --name-status 07a15ba <final head>`:

```text
M	docs/tasks/INDEX.md
A	docs/tasks/T0023-clerk-sign-in/08-claude-review-r2.md
A	docs/tasks/T0023-clerk-sign-in/09-merge-record.md
```

The `INDEX.md` change is the T0023 row only. The merge is pinned with `--match-head-commit` to the head that contains this file, after the diff above is re-run against it and every required check is green on it.

## Merge gate (docs/merge-policy.md)
| # | Item | Evidence | Holds |
| --- | --- | --- | --- |
| 1 | Approved scope unchanged | Spec v1 plus addendum v2 under ADR-0002 v2 and the owner's 2026-12-01 decisions on #95 | yes |
| 2 | Independent Claude review `APPROVE_FOR_MERGE` on the reviewed SHA | `08-claude-review-r2.md` (round 1: `06-claude-review-r1.md`) | yes |
| 3 | Claude Senior QA pass on the reviewed SHA | `08-claude-review-r2.md` (run 46680697584 attempt 2: keyless 2 passed, configured 118 passed against the keyless build) | yes |
| 4 | Senior Designer fidelity review (UI changes) | No new visual design: Home content moved unchanged; `/login` is Clerk's component in the existing shell, axe clean at four widths | n/a |
| 5 | Codex cross-check (Claude-authored code) | Codex wrote all code; Claude's change is a docs-only redaction | n/a |
| 6 | All required checks green on the head SHA, branch up to date | checked on the final head immediately before merging; 0 commits behind `main` | yes |
| 7 | No open blocking finding; threads resolved | B1 resolved; N1 accepted; no review threads open | yes |
| 8 | Hard boundary untouched, or Phil's approval linked | Authentication and Clerk credentials approved via ADR-0002 v2 (#100) and the owner's decisions on #95; the owner created the Clerk app and the repository secrets himself | yes |
| 9 | PR body uses `Refs #N`, no closing keyword | PR #106 body | yes |

## After merge
Close #93 only after `e2e` passes on `main` for the merge commit, linking that run. Local development: the owner may now add the Clerk keys to the repo-root `.env` (`.env.*` and `.clerk/` are ignored from this merge on).
