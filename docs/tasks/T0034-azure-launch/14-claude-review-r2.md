# T0034 · README database setup fixes · Claude review and QA · round 2

| Field | Value |
| --- | --- |
| Task | T0034-azure-launch |
| Step | 14 · Code review and QA, round 2 |
| Author | Claude (code reviewer and senior QA) |
| For | The merging Claude |
| Date (UTC) | 2026-12-25 16:26 |
| PR | #144 |
| Commit reviewed | `3b4d58dffc86066eab5baf98f4b660839bbf5810` |
| Responds to | `13-claude-handoff.md` |
| Verdict | `APPROVE_FOR_MERGE` |

## Summary
R1 and R2 of round 1 are fixed, all nine CI checks are green on this SHA and no blocking finding is open. It cannot merge at this SHA: `main` moved to `16f1041` (#145, backend code) during this review, so the branch is 1 commit behind (gate item 6).

## Findings

| ID | Severity | Rule | File:line | Problem | Required fix |
| --- | --- | --- | --- | --- | --- |
| R1 | closed | Q10 | `infra/azure/README.md:68` | The sentence now says to use exactly `require`, the only value for which every database connection verifies the certificate. This agrees with the round 1 TLS test. | None |
| R2 | closed | Q6 | `infra/azure/README.md:57` | The README now says to continue only after `psql` reports the user `khondi_migrate`, and why. This agrees with the round 1 mistyped-password test. | None |
| R3 | non-blocking, open | Q10 | `docs/tasks/INDEX.md`, PR body | The T0034 row does not mention this follow-up. The PR body still says the blocks were not run in `psql` and both reviews are pending. | Update the row in the merge record commit and refresh the PR body before merge. |

No new findings.

## Code review checklist
- [x] Matches the requested scope (R6 and R7 of #132); no spec exists (Q1)
- [x] Diff against `origin/main` is small and focused: the README (+23/-3) and three handoff or review files (Q2, Q3)
- [x] No TODOs, stubs, placeholders or fake data (Q4)
- [x] No dead or speculative code (Q5)
- [x] Errors: the manual `\connect` failure is now covered (Q6)
- [x] Inputs: not applicable (Q7)
- [x] Typing: not applicable (Q8)
- [x] No behavior change in code, so no new test needed (Q9)
- [x] `13-claude-handoff.md` claims only `git diff --check` and states what was not run (Q10); see R3
- [x] Existing patterns: README structure kept (Q11)
- [x] No new dependencies (Q12)
- [x] No filler (Q13)
- [x] Logging: not applicable (Q14)
- [x] No secrets or personal data in the diff or commit messages (Q15)
- [x] No CI or lint settings touched (Q16)
- [x] Architecture: no code or ADR change from this PR

## QA results
Run on the commit above.

| Suite | Command | Status | Evidence |
| --- | --- | --- | --- |
| Whitespace | `git diff --check origin/main...HEAD` | PASS | exit 0 |
| Diff hygiene | `python scripts/check_diff_hygiene.py origin/main` | PASS | `Diff hygiene: no violations.` |
| README blocks in interactive `psql` | not rerun | PASS (carried from `12-claude-review-r1.md`) | `git diff 37e1794 HEAD -- infra/azure/README.md` changes prose only; all six `sql` blocks are unchanged |
| `sslmode` behavior | not rerun | PASS (carried from `12-claude-review-r1.md`) | the merged `bf0c46e` is task docs only, so the connection code is unchanged |
| Windows `psql` | | NOT RUN (no `psql` on this machine) | |
| Backend, frontend, replay evals, Playwright locally | | NOT RUN (docs-only change) | covered by CI below |
| CI on the PR, this SHA | [run](https://github.com/phuc-minu/Khondi/actions/runs/51813391614) | PASS | detect, diff-hygiene, repo-tooling, secret-scan, backend, frontend, images, e2e, stack: all `success`; none pending |
| Azure | | NOT RUN (no Azure access authorized) | |

## Merge gate items
- [x] Reviewer session did not write this code; Codex cross-check reported PASS on this SHA (PR comment)
- [x] Not a UI change
- [x] Nothing on the hard boundary: documentation only, no resource, deployment or secret
- [x] PR body uses `Refs #132`; no closing keyword in the body or commit messages
- [ ] Branch up to date with `main`: **no**, 1 commit behind (`16f1041`, #145)

## Acceptance criteria coverage

| # | Criterion | Verified how | Result |
| --- | --- | --- | --- |
| 1 | #132 R6: following the README in interactive `psql` sets both passwords and runs every grant | round 1 paste test; blocks unchanged | pass |
| 2 | #132 R7: README states that both connection strings need `?sslmode=require` | diff review and round 1 TLS test | pass |

## Next step
`APPROVE_FOR_MERGE` on `3b4d58dffc86066eab5baf98f4b660839bbf5810`. Before merging, bring the branch up to date with `main`. Under [evidence-only commits](../../merge-policy.md#evidence-only-commits), that merge voids this verdict and the Codex one, so review, QA, the cross-check and CI must be confirmed on the new SHA. `16f1041` changes the Anywhere provider, its tests and task docs, none of which this PR touches. R3 is handled with the merge record.

This was the second review round. Keep #132 open after merge, because R3, R4, R5 and R8 of that issue remain.
