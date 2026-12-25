# T0034 · README database setup fixes · Claude review and QA · round 3

| Field | Value |
| --- | --- |
| Task | T0034-azure-launch |
| Step | 15 · Code review and QA, round 3 (confirmation after merging `main`) |
| Author | Claude (code reviewer and senior QA) |
| For | The merging Claude |
| Date (UTC) | 2026-12-25 16:31 |
| PR | #144 |
| Commit reviewed | `67872f04d5eb5abc150e88652af915176ee6b0f6` |
| Responds to | `14-claude-review-r2.md` |
| Verdict | `APPROVE_FOR_MERGE` |

## Summary
Review passes: the README is unchanged since round 2, the branch is current with `origin/main` (`16f1041`) and R3 is resolved. Do not merge yet: CI checks `e2e` and `stack` were still running.

## Findings

| ID | Severity | Rule | File:line | Problem | Required fix |
| --- | --- | --- | --- | --- | --- |
| R3 | closed | Q10 | `docs/tasks/INDEX.md:40`, PR body | The T0034 row now lists #144, and the PR body describes what was tested. | None |

No new findings.

## Code review checklist
- [x] Matches the requested scope (R6 and R7 of #132); no spec exists (Q1)
- [x] Diff against `origin/main` is docs only: the README, five T0034 files and the T0034 INDEX row (Q2, Q3)
- [x] Q4 to Q16: unchanged from `14-claude-review-r2.md`; the only new content of this PR is that record and the INDEX row

## QA results
Run on the commit above.

| Suite | Command | Status | Evidence |
| --- | --- | --- | --- |
| README unchanged | `git diff --exit-code 3b4d58d HEAD -- infra/azure/README.md` | PASS | exit 0 |
| Branch current | `git rev-list --left-right --count origin/main...HEAD` | PASS | `0 7` |
| Whitespace | `git diff --check origin/main...HEAD` | PASS | exit 0 |
| Diff hygiene | `python scripts/check_diff_hygiene.py origin/main` | PASS | `Diff hygiene: no violations.` |
| `psql` paste and TLS tests | not rerun | PASS (carried from `12-claude-review-r1.md`) | SQL blocks unchanged; `16f1041` changes the Anywhere provider, its tests and task docs, not the connection code |
| Backend, frontend, replay evals, Playwright locally | | NOT RUN (docs-only PR) | covered by CI below |
| CI on the PR, this SHA | [run](https://github.com/phuc-minu/Khondi/actions/runs/51814490924) | NOT COMPLETE at 16:31 | `success`: detect, diff-hygiene, repo-tooling, secret-scan, backend, frontend, images. In progress: `e2e`, `stack` |
| Windows `psql`, Azure | | NOT RUN (no `psql` here; no Azure access authorized) | |

## Merge gate items
- [x] Codex cross-check reported PASS on this SHA (PR comment, 16:28 UTC)
- [x] Reviewer session did not write this code
- [x] Not a UI change
- [x] Nothing on the hard boundary in this PR's diff
- [x] PR body uses `Refs #132`; no closing keyword
- [x] Branch up to date with `main` at 16:31
- [ ] All required checks green: `e2e` and `stack` pending

## Acceptance criteria coverage

| # | Criterion | Verified how | Result |
| --- | --- | --- | --- |
| 1 | #132 R6: following the README in interactive `psql` sets both passwords and runs every grant | round 1 paste test; blocks unchanged | pass |
| 2 | #132 R7: README states that both connection strings need `?sslmode=require` | round 1 TLS test and round 2 diff review | pass |

## Next step
`APPROVE_FOR_MERGE` on `67872f04d5eb5abc150e88652af915176ee6b0f6`. Merge only after `e2e` and `stack` succeed and while the branch is still current. Keep #132 open after merge, because R3, R4, R5 and R8 of that issue remain.
