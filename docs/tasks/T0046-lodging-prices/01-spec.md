# T0046 · Realistic lodging prices · Spec

| Field | Value |
| --- | --- |
| Task | T0046-lodging-prices |
| Step | 1 · Spec (Gate 1 proposal) |
| Author | Claude (architect) |
| For | Phil (approval), then Codex (implementation) |
| Date (UTC) | 2027-01-01 00:14 |
| Spec version | v1 |
| Based on | `main` at `72c91fd` |
| Product review | [Codex Product Manager, #186](https://github.com/phuc-minu/Khondi/issues/186#issuecomment-8260174344), P1. See "Where this differs" |
| Related | #186, epic #94, [T0040](../T0040-believable-prices/01-spec.md) |

## Goal
As a traveller, I want lodging priced at what my whole group would normally pay, so a trip does not look affordable when it is not.

## The problem
Against Booking.com on 2026-12-31, 8 of 10 lodging estimates were below the middle price with tax and fees. Boston was $420 against $817. Everglades City was the other way round: $300 against $222. The AI barely adjusts for the city, so adding a flat percentage would make some places worse.

## What the traveller sees
**1. Prices.** Lodging means a typical mid-range private stay for everyone, every night, with estimated taxes and required fees.

**2. One new sentence**, once above a five-place list, and once near the budget comparison on a single estimate or an opened breakdown:

> Lodging assumes a mid-range stay for your whole group, including estimated taxes and required fees. Check current rates for your dates before relying on this budget.

The "AI estimate" label stays.

## Decisions for Phil
| # | Proposed | Reason |
| --- | --- | --- |
| D1 | **Include taxes and required fees in Lodging** | It is what the traveller pays |
| D2 | **Aim for mid-range**, not the cheapest or luxury | A bargain may be gone or too small for the group |
| D3 | **"Close enough" is within 25% of the middle price** | A limit for our test, not a promise to travellers |
| D4 | **Apply it to lists and to single named places** | The same trip should not use two standards. Named places were not part of the earlier check |

## Scope
**API**
1. New versions of the blank list, country list and single estimate instructions. Each asks for:
   - the typical mid-range price in that place on those dates, judged place by place;
   - enough private rooms or units for everyone, including children, without multiplying a shared room by the number of people;
   - every night, with taxes and required fees counted once, in Lodging and not under Other.
2. The rest of each instruction keeps its meaning. Shortening to make room is allowed.

**Web**
3. The sentence above, as normal visible text that screen readers reach.

**Unchanged:** the breakdown instruction, which just passed its live run; T0040's minimum prices; order, notices, page layout otherwise, API response shape, size and time limits, and two attempts. If an instruction does not fit its size limit, Codex stops and reports it.

**Out of scope:** live prices, scraping, booking, new form fields, a flat increase, rules for particular cities, and the illustrative example trip.

## Acceptance criteria
1. All three instructions ask for everything in Scope 1, under new version names. The breakdown instruction sends exactly the same text as today.
2. The sentence appears exactly once on a blank list, a country list, an opened breakdown and a single estimate. It does not appear on errors or the example trip. It wraps at 320 px, 390 px and desktop with no sideways scrolling, and axe checks pass.
3. With a fake provider, a Boston trip with $500 left for lodging shows $80 under at $420 and $317 over at $817. The opened breakdown keeps the card's lodging, total and difference.
4. T0040's minimums still hold for eight people for one night: $120 lodging and $80 food pass, $1 less of either is refused. The $100 family test still passes.
5. A test proves that trips that fit today's size limits still fit, including the longest place names.
6. All CI jobs pass with real output. No new dependency or migration.
7. **Before merge:** the comparison below passes.
8. **After merge:** the live check below passes.

## Test plan
| Criterion | Test type | What the test proves |
| --- | --- | --- |
| 1, 3, 4, 5 | backend unit and integration with a fake provider | Instructions, amounts, refusals and size |
| 2, 3 | Playwright with a fake API | What travellers see |
| 7 | paid comparison by Claude | Whether prices get closer |
| 8 | live check by Claude | Whether the real pages are clear |

## Comparison before merge (Claude, once)
Today's instruction and the new one, on the same searches, with all lists kept. Codex adapts the comparison tool from #184, and tests its arithmetic with made-up lists.

| Trip, from October 3, 2027 | Budget | Lists per version |
| --- | ---: | ---: |
| New York, 2 adults, 2 nights, blank | $1,200 | 4 |
| Miami, 2 adults, 2 nights, blank | $900 | 4 |
| Miami to Morocco, 2 adults, 2 nights | $2,400 | 4 |
| Detroit, 4 adults and 4 children, 1 night, blank | $100 | 2 |

The first three match the trips behind the earlier check. Their budgets are higher so that some places fit, which rule 3 needs.

**The price to compare with.** On the same day I search Booking.com for every place that both versions listed, for the same dates and group, in US dollars. I take the middle price of the first ten different places to stay, with mandatory charges included. Fewer than seven results means the place is not scored. I use the free search I used before, with no personal details and no booking.

**It passes if**, using each version's average lodging for a place:
1. **Close:** at least 80% of scored places are within 25% of the middle price, and none is more than 35% away in either direction.
2. **Better:** the typical gap is smaller than with today's instruction.
3. **Fewer false "fits":** replace lodging with the middle price and keep the other costs. The new version has no more trips that wrongly look affordable than today's, as a share of its lists' places, and none that ends up over by more than 10% of the budget.
4. **Still usable:** every new list has five valid places within 4.7 seconds, retries included. All ten Detroit family places are over budget.

**It is inconclusive**, not passed, with fewer than eight scored places, or without at least two places above $250 a night and two below $150 by the middle price, or if no trip looks affordable under either version.

The family trip is checked against Booking.com too, but only reported, because matching rooms for eight is less exact.

**If it fails or is inconclusive**, nothing merges and the numbers go to Phil. There is no second run without a new approval.

## Live check after merge (Claude, once)
One blank list, one country list, three breakdowns from each, and three named places: Boston, Fes and Fort Myers. It passes if all open, the sentence shows once on every page, cards match their breakdowns, and no page says lodging leaves out taxes or required fees, or charges them again under Other. Named prices are compared with Booking.com and reported, not scored.

## Where this differs from the product review
1. **No fixed control cities.** The review requires Boston, Washington, Fort Myers and Everglades City. The AI picks the places, so the run could fail only because one was missing. This spec requires expensive and cheap places instead.
2. **Eight places, not ten.** Both versions must list a place for it to count, and ten is not certain.
3. **The breakdown text is not filtered.** None of the last ten breakdowns said that lodging taxes were left out. The live check looks for it.

## Cost
**Cap: $0.11** for the comparison and the live check together.

| Part | Worst case, every call retried |
| --- | ---: |
| Comparison, 28 lists | $0.068 |
| Live check, 2 lists, 6 breakdowns, 3 named places | $0.040 |
| **Total** | **$0.108** |

Recent runs cost about a tenth of their worst case.

## Risks
- **It may fail.** The AI has no live prices, and wording alone may not teach it how cities differ. Then the honest next step is a real price source, which is a separate decision.
- **More trips will show as over budget.** That is the point, but lists may look less encouraging.
- **Booking.com's first ten results lean towards central hotels**, so the middle price is a guide, not the truth.

## Size
About 60 lines in the app, plus about 200 for the tool and tests. One PR.

## Approval request
Phil, approving this approves **T0046 spec v1**: D1 to D4, the new sentence, the pass rules, and one comparison plus one live check for at most **$0.11** together. It does not approve any deployment, or any limit change.
