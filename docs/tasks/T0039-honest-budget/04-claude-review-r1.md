# T0039 · Honest budget answers · Claude review and QA, round 1

| Field | Value |
| --- | --- |
| Task | T0039-honest-budget |
| Step | 4 · Code review, QA and design check |
| Author | Claude (did not write this code) |
| For | Claude merge gate |
| Date (UTC) | 2026-12-30 23:00 |
| PR | #163 |
| Reviewed head SHA | 49e659d7d72331ed92a308888b9eb16f9c5fd082 |
| Verdict | APPROVE_FOR_MERGE |

## Code review
The change matches [spec v1](01-spec.md) and adds nothing else. The 10-times rule is gone from both paths. `budget_option` is the only place that writes the sentence, so single estimates and breakdowns cannot differ. The 5% test uses whole cents (`change * 20 <= budget`). Prompts, schemas, limits and the API contract are unchanged. No finding.

## QA
| Check | Result |
| --- | --- |
| Backend, real PostgreSQL 16: estimate API 47, Anywhere API and list 52, provider and comparison 84 | 183 passed |
| Ruff check and format | passed |
| Fault 1: 5% boundary made exclusive | caught, 2 tests failed |
| Fault 2: the AI's sentence shown instead of Khondi's | caught, 2 tests failed |
| Word list | "Costa Rica beaches", "Great value" and "Pacific coast" show. "Low-cost eats", "Affordable food" and "Fits your budget" are hidden |
| All nine required checks on this SHA | [passed](https://github.com/phuc-minu/Khondi/actions/runs/52856506607), including 174 signed-in browser tests |

My first run of the estimate API file had 15 failures. The export I tested lacked `frontend/e2e/fixtures/budget-errors.json`, which those tests read. `main` failed the same way without it, and all 47 passed once it was added.

## Design check
The change adds no new element or style: one sentence is reworded in place, and a card can have one line fewer. The browser tests check overflow, focus and axe at 320 px, 390 px and 1280 px with a $2,700 overage. I did not look at screenshots before the merge. The live run will include a visual check.

## Acceptance criteria
1–8 pass. 9 is the live run after merge.
