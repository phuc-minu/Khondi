# T0039 · Honest budget answers · Spec

| Field | Value |
| --- | --- |
| Task | T0039-honest-budget |
| Step | 1 · Spec (Gate 1 proposal) |
| Author | Claude (architect) |
| For | Phil (approval), then Codex (implementation) |
| Date (UTC) | 2026-12-30 22:30 |
| Spec version | v1 |
| Based on | `main` at `d6c4bc4` |
| Product review | [Codex Product Manager, T0039](https://github.com/phuc-minu/Khondi/issues/158#issuecomment-8236650207), P1. Wording and rules followed in full |
| Related | #158, #127, epic #94; [T0032 live comparison](../T0032-prompt-v4/09-live-comparison.md) |

## Goal
As a traveller with any budget, I want to see what the trip costs and one clear answer on whether it fits, so I can decide what to change.

## What the traveller gets
**1. Small budgets get an answer (#158).** Today Khondi rejects an estimate when any category costs more than 10 times the budget. A family of eight with $100 most likely gets "We couldn't complete this estimate." After this change they see the estimate, for example "The estimated total is $1,400 over your $100 budget."

**2. The sentence always matches the total (#127).** Today the AI writes it, and it can say "near" for a trip that is 14% under. After this change Khondi writes it from the calculated total:

| Total compared with the budget | Sentence |
| --- | --- |
| More than 5% under | The estimated total is $700 under your $5,000 budget. |
| Within 5%, under | The estimated total is close to your $5,000 budget, at $250 under. |
| Exactly equal | The estimated total matches your $5,000 budget. |
| Within 5%, over | The estimated total is close to your $5,000 budget, at $250 over. |
| More than 5% over | The estimated total is $700 over your $5,000 budget. |

It appears on single estimates and on opened breakdowns. Cards in the five-place list keep their short "Under budget by $700" line.

**3. Card reasons stop talking about money.** Each card has a short AI reason, such as "Walkable neighborhoods and live music." A reason that mentions price or budget is hidden, because it could contradict the figures beside it.

## Decisions
| # | Decision | Reason |
| --- | --- | --- |
| D1 | Remove the 10-times rule and add no new limit | The existing $1,000,000 limit per category, the item sums and the format checks stay |
| D2 | Leave the AI prompts and output formats alone. The AI still returns its sentence, and Khondi ignores it on single estimates and breakdowns | Changing a prompt could change prices and would need a new paid comparison. The unused sentence costs a few tokens. Remove it at the next prompt change |
| D3 | The web page hides money reasons using a fixed word list | No API change. The list is the whole words budget, price(s), priced, cost(s), cheap, cheaper, cheapest, affordable, inexpensive, expensive and USD, plus the $ sign, ignoring case. "Costa Rica" is not hidden |

## Scope
**In scope**
1. `service.py` and `anywhere.py`: remove the 10-times rule.
2. `service.py`, `budget_option`: build `summary` from the budget and total, in whole cents. Amounts look like the page's own (`$1,400`, `$1,400.50`). The API field and its type stay the same.
3. `AnywhereResults.tsx`: hide a money reason, including its screen-reader reference.
4. `evals/estimate_comparison.py`: remove the summary table and its #127 text, which would now only repeat Khondi's own sentence.
5. Tests for the above, and fixtures or browser stubs that expect the old sentence.

**Out of scope:** prompts, models, prices, limits, attempts, timeouts, list order, the exact under/on/over line, the New Orleans example page and the older fallback model.

## Acceptance criteria
1. With a fake provider: Detroit to New Orleans, 4 adults and 4 children, one night, $100 budget, $1,200 flights and a $1,500 total is rejected before the change. After it, the first attempt succeeds and shows $1,500 and $1,400 over.
2. A blank search and a country search where every place is far over budget show all five in the same order, with full overages. An opened breakdown matches its card.
3. For a $5,000 budget: $4,300 reads $700 under; $4,750 and $5,250 are close; $4,749.99 and $5,250.01 are not; $4,999.99 and $5,000.01 are close with the right direction; $5,000 matches exactly.
4. When the AI's sentence says the opposite, the page still shows Khondi's sentence, on single estimates and breakdowns.
5. "Fits your budget" is not shown on a card. "Walkable neighborhoods and live music" is. A card with a hidden reason still opens, and its accessible description has no broken reference.
6. Still rejected, with the existing messages and retries: negative amounts, amounts above $1,000,000, items that do not add up, changed breakdown prices, and lists that are short or repeat a place.
7. At 320 px, 390 px and desktop widths, large overages and the new sentence fit with no sideways scrolling. Focus, screen-reader and axe checks pass.
8. All lint, type, coverage and CI jobs pass with real output. No new dependency.
9. **Live, after merge:** the run below passes.

## Test plan
| Criterion | Test type | What the test proves |
| --- | --- | --- |
| 1, 2, 3, 4, 6 | backend unit and integration with a fake provider | Answers, wording at each boundary, and rejections |
| 5, 7 | frontend unit and Playwright with a fake API | What travellers see |
| 9 | live run by Claude | The cause of #158 is confirmed and fixed |

## Live run (Claude, after merge)
The likely cause of #158 is not confirmed, because the failed answers were not kept. Three calls check it on the local copy: the Detroit family trip to New Orleans, the same trip with a blank destination, and one breakdown from that list. All three must show an answer whose sentence or line matches its total. **Cap: $0.05.** Worst case is $0.027. If one fails, the result returns to Phil.

## Dependencies
None.

## Risks
- **An absurd price could be shown.** Without the 10-times rule, the AI could give a wildly high amount under $1,000,000 and the page would show it. The rule was a weak guard, because it allowed $50,000 flights on a $5,000 budget. The estimate label stays on every result.
- **The word list is simple.** An unusual money phrase, such as "easy on the wallet", would still show.

## Size
About 40 lines plus tests. One PR.

## Approval request
Phil, merging this PR approves **T0039 spec v1**, including one live run of at most **$0.05**. It does not approve any deployment, or any price, limit or prompt change.
