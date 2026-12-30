# T0040 · Believable list prices · Spec

| Field | Value |
| --- | --- |
| Task | T0040-believable-prices |
| Step | 1 · Spec (Gate 1 proposal) |
| Author | Claude (architect) |
| For | Phil (approval), then Codex (implementation) |
| Date (UTC) | 2026-12-30 23:20 |
| Spec version | v1 |
| Based on | `main` at `c16a719` |
| Product review | [Codex Product Manager, T0040](https://github.com/phuc-minu/Khondi/issues/164#issuecomment-8237784179), P1. Three points differ, see "Where this differs" |
| Related | #164, epic #94; [T0039 spec](../T0039-honest-budget/01-spec.md) and its live run (#165) |

## Goal
As a traveller with a firm budget, I want every suggested place priced for my whole group and stay, so Khondi never tells me an unaffordable trip fits.

## The problem
For eight people, one night and $100, the five-place list showed places at $80 to $100, "under" or "on" budget. The one breakdown opened had $80 of flights and $0 for lodging and food. This was one search. It is not known how often it happens.

## What the traveller gets
| Situation | Today | After |
| --- | --- | --- |
| Lodging or food is $0 or a token amount | Shown as a real price | The answer is refused and retried once |
| All five places are over budget | Five overages, no summary | The same, under "None of these estimates fit your $100 budget." |
| The retry is also refused | – | The existing message: "We couldn't complete this estimate." or "We couldn't get five city estimates for [country]." with the existing buttons |
| The traveller's own city | Can be suggested | Not suggested |
| Travel by car, bus or train | Can land under "Flights" | Under "Ground transport", with $0 flights |
| Breakdown "Basis" column | Can say "Supplied amount: 0 cents." | Khondi's own wording, below |

**Basis wording on breakdowns opened from a list**

| Row | Amount above $0 | $0 |
| --- | --- | --- |
| Flights | Estimated round-trip airfare for 8 travellers. | No airfare assumed. |
| Lodging | Estimated lodging for 8 travellers for 1 night. | – |
| Food | Estimated meals for 8 travellers across the trip. | – |
| Ground transport | Estimated ground travel for the trip, including any travel to and from the destination by road or rail. | No ground transport costs assumed. |
| Activities | Estimated activities for the group. | No paid activities assumed. |
| Other | Estimated additional trip expenses. | No other expenses assumed. |

## Decisions
| # | Decision | Reason |
| --- | --- | --- |
| D1 | **Minimums:** lodging at least **$15** and food at least **$10**, for each traveller for each night, children included. An equal amount passes | Simple and testable. For the family of eight, any total below $200 is refused |
| D2 | **Better instructions to the AI** are the main fix. The minimums are the safety net | An answer refused twice becomes an error, so the first answer needs to be right |
| D3 | The minimums apply to five-place lists only | A single named estimate already priced this trip believably, at $3,460 |

**Would the minimums refuse good answers?** I checked all 100 prices from the last two live runs. None would be refused. The lowest was $27.50 for lodging and $16.67 for food, per traveller per night.

## Where this differs from the product review
1. **Lodging minimum.** The review suggests $25 a night however many people travel. That would accept $25 for eight. This spec uses $15 per traveller per night.
2. **"Ground transport" label.** The review limits it to breakdowns opened from a list. This spec uses it on single estimates too, so the same table always has the same rows. Only the label changes.
3. **Assumptions and explanations.** The review covers the Basis column. The live run also showed "Amounts were provided in cents" under Assumptions, so the AI is told not to describe its instructions anywhere.

## Scope
**A · API**
1. **List prompts** (`anywhere-list` and `country-list`, new versions):
   - Price every place as this group would normally pay, even when all five end up far over budget.
   - Always include lodging for every night and food for everyone.
   - Put travel by road or rail, with fuel, tolls and parking, under Local transport, and use $0 flights when nobody flies.
   - Never suggest the origin city.
   - Describe the place in the reason, not its price, budget or practicality.
   - The data-only and no-live-price rules stay.
2. **Checks before any card is shown:** the minimums in D1, and no suggestion that matches the origin. A match ignores case and spacing. It also matches on the name before the comma when either one has no comma, so "Detroit" matches "Detroit, Michigan", but "Springfield, Illinois" does not match "Springfield, Missouri". A failed check is an incomplete answer, with the existing retry and time rules.
3. **Breakdowns:** Khondi writes the Basis text from the category, amount and trip. The breakdown prompt (new version) keeps the six amounts, and must not mention supplied amounts, cents, conversion or its instructions.

**B · Web**
1. The "None of these estimates fit your [budget] budget." line above the cards, only when all five are over.
2. "Local transport" shows as "Ground transport", including in "Breakdown for Ground transport". The API name stays the same.

**Out of scope:** new form questions (such as "are you driving?" or "staying with family?"), the named-estimate prompt, live prices, limits, prices, time limits, attempts, list order and the output format sent to the AI.

## Acceptance criteria
1. The original answer ($80 of flights and $0 elsewhere) is refused. So is one with $1 for lodging and food.
2. The minimums pass at the exact amount and fail at $1 less. Tested for 1 adult for 3 nights, 4 adults and 4 children for 1 night, and 8 adults and 6 children for 14 nights.
3. A refused answer followed by a good one shows five cards. Two refused answers, or one with too little time to retry, show the message above, no cards and the kept form entries.
4. A drive with $0 flights and a real ground transport amount is accepted.
5. The origin rule works for each example in A2, on both list types. "United States" from Miami does not suggest Miami.
6. Five over-budget places show the new line before the first card in reading order. One place on or under budget hides it.
7. A breakdown whose AI text says "Supplied amount: 0 cents." shows Khondi's wording. Singular and plural are right for 1 traveller and 1 night. Amounts still match the card.
8. The input and output ceilings, two attempts, 4.7-second deadline and worst-case cost per report are unchanged.
9. At 320 px, 390 px and desktop widths there is no sideways scrolling. Focus, keyboard, screen-reader and axe checks pass.
10. All lint, type, coverage and CI jobs pass with real output. No new dependency.
11. **Live, after merge:** the run below passes.

## Test plan
| Criterion | Test type | What the test proves |
| --- | --- | --- |
| 1–5, 7, 8 | backend unit and integration with a fake provider | Refusals, boundaries, retries, wording and cost |
| 6, 7, 9 | frontend unit and Playwright with a fake API | What travellers see |
| 11 | live run by Claude | Whether the AI really prices better, and speed |

## Live run (Claude, after merge)
Twelve signed-in searches, once each, right after an API restart: the ten blank T0033 trips, the Detroit family, and Miami to Morocco (2 adults, 2 nights, $400). Then three breakdowns: Detroit, Miami and Morocco. The run passes if:
- every search shows five usable cards in under 5,000 ms, measured as in T0033;
- no place is the origin city, and Morocco's five are cities in Morocco;
- I find no clear cost mix-up on reading all 60 prices, and no reason or breakdown describes the AI's instructions;
- the Detroit family's five totals are all over budget.

I will also report how many answers were refused and why. **Cap: $0.04.** Worst case is $0.0378. If any case fails, the result returns to Phil.

## Dependencies
None.

## Risks
- **A price can pass and still be wrong.** $200 for eight people passes the check but is still low. The instructions, not the minimums, have to get prices right.
- **Very cheap trips can be refused.** Camping, or staying with family for free, falls below the minimums. The form does not ask about these, so Khondi prices paid lodging.
- **More refusals mean more waiting or errors.** The live run measures this.
- **A town that shares the origin's name** is left out when the traveller types only the name.

## Size
About 90 lines plus tests. One PR.

## Approval request
Phil, merging this PR approves **T0040 spec v1**: the three differences from the product review above, the new AI instructions, and one live run of at most **$0.04**. It does not approve any deployment, or any limit or price change.
