# T0035 · Show affordable places first · Claude review and QA · round 1

| Field | Value |
| --- | --- |
| Task | T0035-affordable-first |
| Step | 04 · Code review and QA, round 1 |
| Author | Claude (code reviewer and senior QA) |
| For | The merging Claude |
| Date (UTC) | 2026-12-25 16:45 |
| PR | #148 |
| Commit reviewed | `13308dce71321f247147a03ef3fee22452fc5799`. This is Codex's `13308dce71321f247147a03ef3fee22452fc5799` with `main` merged in; `backend/` and `frontend/` are identical in both |
| Responds to | `03-codex-handoff.md` |
| Verdict | `APPROVE_FOR_MERGE` |

## Summary
The change matches [spec v1](01-spec.md). Both server sorts share one rule, the web check accepts only the new order, and tests cover both paths.

## Findings
| ID | Severity | Rule | File:line | Problem | Required fix |
| --- | --- | --- | --- | --- | --- |
| R1 | non-blocking | Q5 | `anywhere.py`, `budget_order` | With one shared budget, "within budget first, then cheapest" is the same as sorting by total. The first part of the key is redundant | None. It states the product rule directly, and the web check explains the equivalence |

## Code review checklist
- [x] Matches the spec, nothing extra. A list in the old order now reports `estimate_incomplete` with status 502, as criterion 6 asks (Q1)
- [x] Small and focused. The shared `incomplete` message replaces a duplicate constant (Q2, Q3, Q11)
- [x] No stubs, dead code, suppressions or new dependency (Q4, Q5, Q8, Q12)
- [x] The web check validates totals, status and index before order (Q7)
- [x] Tests distinguish the old order from the new one and fail without the change (Q9)
- [x] The handoff gives real output and lists what was left to CI (Q10)
- [x] No logging, secret or gate change (Q14 to Q16)

## QA results
Run on a clean export of Codex's commit.

| Suite | Command | Status | Evidence |
| --- | --- | --- | --- |
| Backend lint and format | `ruff check .`, `ruff format --check .` | PASS | `All checks passed!`, `59 files already formatted` |
| Order and contract tests | `pytest tests/test_anywhere.py tests/test_budget_contract.py` | PASS | `18 passed in 36.03s` |
| Frontend unit | `vitest run` | PASS | `Tests 149 passed (149)` |
| Types, database-backed tests, build, Playwright, stack | CI on the PR | See merge gate | Verified by the merging Claude on the final head |

| Deliberate change | Result |
| --- | --- |
| Old closest-first order in the report path | 2 failed |
| Old closest-first order in the five-option estimate path | 2 failed |
| Equal totals reversed | 2 failed |
| On-budget places grouped with over-budget ones, dearest first | 6 failed |

## Merge gate items
- [x] Codex wrote the code; Claude did not
- [x] No markup, styling or wording changed, so designer fidelity review does not apply. Playwright checks order, focus, axe and layout
- [x] Nothing on the hard boundary
- [x] PR body uses `Refs #94` with no closing keyword

## Acceptance criteria coverage
| # | Criterion | Verified how | Result |
| --- | --- | --- | --- |
| 1–4 | Order, on budget, all over, ties | Parametrized test on both server paths, and the mutations above | pass |
| 5 | Breakdown matches its card | Existing replay now also checks the destination and a reordered list | pass, subject to CI |
| 6 | Old order rejected | Route unit test returns `estimate_incomplete` | pass |
| 7 | Keyboard and layout | Playwright tabs through all five in visual order | pass, subject to CI |
| 8 | All checks | Local results above and CI | pass, subject to CI |

## Next step
The merging Claude completes the merge gate in `05-merge-record.md`.
