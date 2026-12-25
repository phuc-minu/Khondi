# T0035 · Show affordable places first · Spec

| Field | Value |
| --- | --- |
| Task | T0035-affordable-first |
| Step | 1 · Spec (Gate 1 proposal) |
| Author | Claude (architect) |
| For | Phil (approval), then Codex (implementation) |
| Date (UTC) | 2026-12-25 15:26 |
| Spec version | v1 |
| Product review | [Codex Product Manager, Ordering](https://github.com/phuc-minu/Khondi/issues/94#issuecomment-8069405198). Phil agreed with the recommendation on 2026-12-25 |
| Related | epic #94 Story 1; amends the closest-first order in [T0031](../T0031-destination-options/01-spec.md) and [T0033 v1](../T0033-fast-options/01-spec.md) item 3 |

## Goal
A traveller with a firm budget sees the places they can afford first.

## Context
Five places are sorted by distance from the budget, whichever side they fall on. A place $20 over can appear above one $200 under.

## Scope
**In scope**
1. **New order:** places at or under budget first, then places over budget. Within each group, the lowest total comes first. Equal totals keep the order the provider gave.
2. **One rule on the server,** used by both places that sort five options: `AnywhereList.report` in `anywhere.py` and the five-option path in `service.py`.
3. **The web check** in `frontend/src/lib/anywhere.ts` accepts only the new order. The API and web change together in one PR.
4. The Playwright stub and affected tests use the new order.

**Out of scope:** card content or wording, the prompts, which places are suggested, filters or sort controls, comparison and scoring (#6), and named searches.

## Design
Sort on (over budget, total) with Python's stable sort. `option_index` still points to the provider's original position, so signed reports and breakdowns are unaffected. The report version stays `anywhere-v1` because no field changes.

## Acceptance criteria
1. Given totals of $20 over, $200 under and $900 under, the order is $900 under, $200 under, then $20 over.
2. A place exactly on budget is in the first group, after cheaper places.
3. When all five are over budget, the cheapest comes first and each card shows its overage.
4. Equal totals keep the provider's order.
5. Opening any card after sorting shows the breakdown for that same place and total.
6. The web page rejects a list in the old order as an incomplete estimate.
7. Keyboard order matches visual order, and the axe, 320 px and 390 px checks still pass.
8. All lint, type, coverage and CI jobs pass with real output. No new dependency.

## Test plan
| Criterion | Test type | What the test proves |
| --- | --- | --- |
| 1–4 | unit, on both server paths | The order rule |
| 5 | integration and Playwright | Cards and breakdowns stay matched |
| 6 | frontend unit | The contract check |
| 7 | Playwright | Accessible order and layout |

## Dependencies
None. Build after T0033 v3, because both change `anywhere.py`.

## Size
Under 100 lines plus tests. One PR, with no paid calls.

## Approval request
Phil, merging this PR approves **T0035 spec v1**.
