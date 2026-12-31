# T0043 · Mix nearby and farther places · Spec

| Field | Value |
| --- | --- |
| Task | T0043-near-and-far |
| Step | 1 · Spec (Gate 1 proposal) |
| Author | Claude (architect) |
| For | Phil (approval), then Codex (implementation) |
| Date (UTC) | 2026-12-31 14:56 |
| Spec version | v1 |
| Based on | `main` at `9135088` |
| Product review | [Codex Product Manager, #170](https://github.com/phuc-minu/Khondi/issues/170#issuecomment-8257256499), P1. Two points differ, see "Where this differs" |
| Related | #170, epic #94; [T0040 live run](../T0040-believable-prices/08-live-run.md), [T0033 timing report](../T0033-fast-options/36-timing-report-2.md) |

## Goal
As a traveller who leaves the destination blank, I want both a nearby and a farther idea when I can afford both, so I have a real choice.

## The problem
On the same ten blank trips, places with $0 flights went from 5 of 50 before T0040 to 39 of 50 after. A traveller from Anchorage with $4,500 got five Alaska towns.

$0 flights does not prove a place is near, and each trip ran only once. The likely cause is the ground-travel wording T0040 added to the list prompt. That is not proven.

## Decided by Phil (2026-12-31)
Blank searches offer a mix of near and far places when both fit the budget.

## What the traveller gets
| Situation | Result |
| --- | --- |
| Near and far both fit the budget and dates | At least one practical nearby place and one clearly farther place, both on or under budget |
| Only nearby places fit | Nearby places, then the most affordable others if needed |
| Nothing fits | Five places marked over budget, with the existing notice |

The page, wording, order and price minimums do not change. Farther places can be in the U.S. or abroad.

## Decisions
| # | Decision | Reason |
| --- | --- | --- |
| D1 | **Change the AI's instruction, with no rule in the code** | A quota or distance limit would refuse good answers, such as an all-driving list for one night |
| D2 | **Compare old and new instructions before merging** | Results vary from run to run, so one run cannot show that the change worked |
| D3 | **If the new one is not better, keep the current one** | A change without a measured gain is not worth its risk |

## Where this differs from the product review
1. **When the comparison runs.** It runs on the PR, before merging, so a worse prompt never reaches `main`.
2. **How time is measured.** The comparison calls the AI directly and measures its reply. The full wait, from submit to five cards, is measured in a short run after merge.

## Scope
**A · List prompt for blank searches** (`anywhere-list`, new version). Add:

> Offer a mix of nearby and farther places when each can plausibly fit the budget after pricing the whole group and stay. Only suggest journeys that leave useful time at the destination.

All T0040 rules stay: independent normal prices, lodging and food for everyone, $0 flights when nobody flies, never the origin city. When little fits, prefer the most affordable feasible places. The country prompt, its version and its behaviour stay the same, though the two now share text in code.

**B · Comparison tool** in `backend/evals`, not part of the running app. It:
- sends the six trips below to the current and new prompts, three times each, alternating which goes first;
- uses the app's own prompt, checks, 4.7-second deadline and retry rules;
- stops before any call that could pass the cap;
- records every answer, refusal, attempt, time and cost;
- writes the lists with the prompt version hidden and a separate key, so I judge them without knowing which is which.

It is tested with a fake provider only. **Codex does not run it live.**

**Out of scope:** country and named searches, breakdowns (T0041), new form questions, card wording, limits, attempts, time limits and the output format.

## The comparison (Claude, before merge)
All trips start October 3, 2027.

| Trip | Kind | Near example | Far example |
| --- | --- | --- | --- |
| Chicago, 2 adults, 4 nights, $3,000 | mix | Milwaukee | New Orleans |
| New York, 2 adults, 10 nights, $10,000 | mix | Philadelphia | Lisbon |
| Anchorage, 2 adults, 6 nights, $4,500 | mix | Seward | Seattle |
| Houston, 1 adult, 3 nights, $800 | tight | Galveston | not required |
| Miami, 2 adults, 2 nights, $400 | tight | Everglades City | not required |
| Detroit, 4 adults and 4 children, 1 night, $100 | tight | any | not required |

For this review only, **near** means about 5 hours or less each way by road or rail. **Far** means more than about 10 hours, or no practical road or rail route. Anything between counts as neither. A list **has a mix** when at least one near and one far place are both on or under budget and practical for the dates.

The new prompt passes if:
1. each mix trip has a mix in at least 2 of its 3 lists;
2. it has more lists with a mix than the current prompt, out of 9;
3. all 18 of its searches return five usable places within the 4.7-second deadline, retries included;
4. on reading all 18 lists, I find no clear cost mix-up, no origin city and no impractical trip, and Detroit's five are all over budget.

If it fails, the PR is not merged and the result returns to Phil. No second paid run without his approval.

## Acceptance criteria
1. The blank prompt has the new instruction and version. The country prompt sends exactly the same text as before.
2. The longest valid input still fits the 4,600 ceiling. Output ceiling, two attempts, deadline and worst-case cost are unchanged.
3. An all-driving list that meets the T0040 minimums is accepted without a retry.
4. All T0040 refusal, retry, order, notice and error tests still pass, including 320 px, 390 px, keyboard and axe checks.
5. The comparison tool stops before the cap, alternates the order, hides versions and records failures, proved with a fake provider.
6. All lint, type, coverage and CI jobs pass with real output. No new dependency or migration.
7. **Before merge:** the comparison passes.
8. **After merge:** the six trips, once each in the browser right after an API restart, all show five usable cards in under 5,000 ms, measured as in T0033.

## Test plan
| Criterion | Test type | What the test proves |
| --- | --- | --- |
| 1–4 | backend unit and integration with a fake provider, existing Playwright | The rules still hold |
| 5 | backend unit with a fake provider | The tool is safe and fair |
| 7, 8 | live runs by Claude | Whether travellers really get a better mix, and speed |

**Cap for both live runs together: $0.11.** Worst case is $0.1017: 42 searches at $0.00242, with every call retried. From the last run, I expect about one cent.

## Dependencies
T0041 merges first, so breakdowns stay the same during this comparison.

## Risks
- **Six trips are a sample.** Other trips can still get a narrow list.
- **Judging near and far is partly opinion.** The rule above and the hidden versions reduce this.
- **Farther places depend on guessed airfares.** Khondi has no live prices, so a far place can look affordable and not be.
- **Tight budgets could get worse.** The three tight trips check for this.

## Size
About 10 lines in the app, plus about 150 for the tool and its tests. One PR.

## Approval request
Phil, merging this PR approves **T0043 spec v1**: the new AI instruction, the comparison and its pass rule, the two differences from the product review, and both live runs for at most **$0.11** together. It does not approve any deployment, or any limit or price change.
