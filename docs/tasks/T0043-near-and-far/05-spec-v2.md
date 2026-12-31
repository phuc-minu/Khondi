# T0043 · Mix nearby and farther places · Spec v2: second and last attempt

| Field | Value |
| --- | --- |
| Task | T0043-near-and-far |
| Step | 5 · Spec change (Gate 1 proposal) |
| Author | Claude (architect) |
| For | Phil (approval), then Codex (implementation) |
| Date (UTC) | 2026-12-31 16:54 |
| Spec version | v2. Adds to [v1](01-spec.md), which stays in force except where this says otherwise |
| Based on | `main` at `3cb51b7`, and the code in #184 |
| Product review | [Codex Product Manager, #170](https://github.com/phuc-minu/Khondi/issues/170#issuecomment-8260122054), P1 |
| Related | #170, epic #94, [first comparison](https://github.com/phuc-minu/Khondi/blob/028ee1c90a4f963bd8975cbbe7cf15ffca4be8d1/docs/tasks/T0043-near-and-far/04-comparison.md) |

## Goal
A traveller with room in the budget gets both a nearby and a farther idea. A traveller with a tight budget gets the cheapest realistic places.

## The problem
The first new instruction gave a mix in 4 of 9 lists, against 2 of 9 today, but failed for Chicago and Anchorage. It also made tight budgets worse: eight people from Detroit with $100 for one night were offered flights at $2,660 to $4,360 in total.

## Decided by Phil (2026-12-31)
One more version. Suggest a far place only when the whole trip fits the budget, and otherwise stick to the cheapest places. If this fails too, the current instruction stays.

## Changes from v1
**1. The instruction.** The two sentences from v1 become:

> Only consider journeys that leave useful time at the destination. Include a farther place only if the whole party's full trip fits the budget. If nearby and farther trips both fit, include at least one of each within budget. Fill all remaining slots with the cheapest feasible choices. Never add flights for variety.

**2. The test trips.** Only Chicago's budget changes, from $3,000 to $4,500. In the first comparison the AI's only far place from there cost $3,760 to $3,940, so $3,000 did not test the choice.

| Trip, from October 3, 2027 | Budget | Kind |
| --- | ---: | --- |
| Chicago, 2 adults, 4 nights | $4,500 | room to choose |
| New York, 2 adults, 10 nights | $10,000 | room to choose |
| Anchorage, 2 adults, 6 nights | $4,500 | borderline |
| Houston, 1 adult, 3 nights | $800 | tight |
| Miami, 2 adults, 2 nights | $400 | tight |
| Detroit, 4 adults and 4 children, 1 night | $100 | tight |

Anchorage stays at $4,500 because that is the case first reported. Far places from there cost about that much, so no fixed number of mixes is required.

**3. The pass rules**, in full. "Near", "far" and "mix" are as in v1. I judge the lists with versions hidden.
1. **Chicago and New York:** each has a mix in at least 2 of 3 lists, and together they have more mixes than the current instruction.
2. **Anchorage:** at least as many lists with a mix, and at least as many with an affordable nearby place, as the current instruction.
3. **Each tight trip**, against the current instruction:
   - at least as many lists with a place that fits, and at least as many fitting places in total;
   - the middle of its three "most expensive place" totals is at most 25% higher;
   - no over-budget place with airfare costs more than every place in the current lists;
   - Detroit's 15 places are all over budget.
4. **All 18 new lists:** five different usable places within 4.7 seconds, retries included. No far place over budget, no starting city, no clear cost mix-up, no impractical trip.

Codex adds a small scoring step to the comparison tool for the parts that are pure arithmetic, tested with made-up lists. I judge near, far, mix and practicality by hand.

## Unchanged
Everything else in v1: price minimums, order, notices, country and named searches, breakdowns, limits, 4.7 seconds, two attempts, the 4,600 ceiling, 36 searches, and the short speed check after merging. The country instruction still sends exactly the same text.

## How it runs
1. Codex updates #184 with the new text, trip and scoring step. The version stays `anywhere-list-v4`, because the first v4 never reached `main`.
2. The tool refuses a second paid run on purpose. This run writes to a new folder, and the first results are kept.
3. I review it, then run the comparison once. If it passes, I merge and do the speed check. **If it fails, #184 is closed, the current instruction stays, and there is no third attempt.**

## Acceptance criteria
v1 criteria 1 to 6 and 8 still apply, with the new text and trip. Also:
1. The tool cannot reuse or overwrite the first run's folder.
2. The arithmetic pass rules are computed by the tool, and tests cover a pass and a failure of each.
3. **Before merge:** the comparison passes every rule above.

## Cost
**Cap: $0.11** for the comparison and the speed check together. Worst case is $0.1017, with every call retried. The first comparison cost $0.0054.

## Risks
- **It may fail again.** The rules are stricter than v1, on purpose.
- **Three lists per trip is a small sample.** The 25% limit is a judgement, not a statistic.
- **The AI does not know real prices**, so "fits the budget" means by its own estimate. #186 looks at lodging estimates separately.

## Size
About 5 lines in the app, plus about 80 for the tool and tests, on top of #184.

## Approval request
Phil, approving this approves **T0043 spec v2**: the instruction, the trips, the pass rules, stopping if it fails, and one comparison plus one speed check for at most **$0.11** together. It does not approve any deployment, or any limit or price change.
