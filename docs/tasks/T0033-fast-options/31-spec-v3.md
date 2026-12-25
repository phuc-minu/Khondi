# T0033 · Five usable destinations in under five seconds · Spec v3 (speed fix)

| Field | Value |
| --- | --- |
| Task | T0033-fast-options |
| Step | 31 · Spec v3 (Gate 1 proposal) |
| Author | Claude (architect) |
| For | Phil (approval), then Codex (implementation) |
| Date (UTC) | 2026-12-25 15:26 |
| Spec version | v3 (amends [v2](07-spec-v2.md) §5 list deadline and list prompt; the rest of v2 stands) |
| Based on | `main` at `d4771fb` |
| Product review | [Codex Product Manager, Story 1](https://github.com/phuc-minu/Khondi/issues/94#issuecomment-8069405198) keeps the under-5-second criterion. What travellers see does not change |
| Related | epic #94; [timing report](30-timing-report.md) |

## Goal
Blank-destination searches show five usable places in under five seconds in all ten test cases, with the same information on each card.

## Why
The [live run](30-timing-report.md) passed 9 of 10. Case 01 was cut off by the API's own 4,000 ms limit. Completed lists took 2.5 to 3.8 s at the provider, nearly all of it spent writing about 320 output tokens. The page added at most about 0.1 s.

## Decisions
| # | Decision | Reason |
| --- | --- | --- |
| D1 | The list deadline goes from 4,000 to **4,700 ms** | It uses time the 5-second target already allows. It leaves 300 ms for saving the cost, signing, and painting the page |
| D2 | The model returns a **shorter list format** | Fewer tokens is the most direct way to shorten the wait |
| D3 | No connection warm-up | Measured from the API container: opening a connection takes a median of 38 ms, and the SDK drops idle ones after 5 s. The gain is too small to justify the code |
| D4 | No faster paid tier, model change or effort change | Prices and model were already decided. A faster tier costs more and would need its own approval |

## Scope
**In scope**
1. **Deadline.** `LIST.seconds` becomes 4.7. The rule that a retry needs at least 2,000 ms left does not change, nor does the web proxy's 6,000 ms limit.
2. **Compact list output.** A provider-only schema replaces `AnywhereList` as the output type of the list prompt:
   - `options`: exactly five of `{place, usd, why}`.
   - `usd`: exactly six whole-dollar integers from 0 to 1,000,000, always in the order Flights, Lodging, Food, Local transport, Activities, Other. The order is stated in both the prompt and the schema description.
   - `why`: the existing reason, about 12 words or fewer.
   - No currency field. The server sets USD.
3. **Conversion.** The server turns this into the existing `AnywhereList`, multiplying by 100 to get cents, before any check, total or signature. Every current validation still applies. `AnywhereList`, the signed token, the API response, the detail prompt and the fixture provider do not change.
4. **Prompt version** `anywhere-list-v2`. The pricing-independence and data-only rules stay word for word.

**Out of scope:** card content or order (see [T0035](../T0035-affordable-first/01-spec.md)), breakdown speed, named searches, token ceilings, prices, limits, retry delays (#135) and hosted use.

## Acceptance criteria
1. A provider answer that completes after 4,000 ms and before the 4,700 ms deadline returns five cards. One still running at the deadline returns `503 provider_unavailable` with reason `timeout`, and the full reservation is kept.
2. Each of the six positions reaches the right category, proven with six different amounts per place through to a matching breakdown.
3. Five or seven amounts, a negative, fractional or oversized amount, four or six places, a duplicate place and an empty reason are each rejected as `invalid_output`. No partial list is shown.
4. The input stays within the 4,600-token ceiling by the existing byte bound, and the output ceiling stays 1,500. The worst-case cost per report does not change.
5. The API and web contracts are unchanged: existing contract and Playwright tests pass without edits, apart from those that build raw provider list replies or assert the deadline or prompt version.
6. All lint, `mypy --strict`, coverage and CI jobs pass with real output. No new dependency, no network and no key in CI.
7. **Live, after merge:** the repeat run below passes 10 of 10.

## Test plan
| Criterion | Test type | What the test proves |
| --- | --- | --- |
| 1 | integration, fake provider with controlled time | The new deadline, and spend kept on timeout |
| 2, 3 | unit and integration | Category order and strict rejection |
| 4 | unit | Bounds and cost are unchanged |
| 5, 6 | existing suites | No contract change |
| 7 | live run by Claude | The speed target |

## Repeat timing run (Claude, after merge)
- The same ten cases, sign-in, measurement and pass rule as v2 §8, on the merged code, starting right after an API restart so the first request counts. Each case runs once, all ten run even if one fails, and a pass on retry does not erase a miss.
- Record output tokens. The goal is at most 260 per list, down from about 320. This is a target, not a pass condition.
- **Price check:** because a list of bare amounts could be put in the wrong order, review all 50 places for swapped or implausible categories, such as zero lodging on an overnight trip. Any clear category swap fails the run.
- **Cap: $0.10**, separate from the T0032 funds. Worst case is $0.0534. Reserve before each attempt and stop before the cap.
- If any case fails, the result returns to Phil.

## Risks
- **It may still miss.** The provider's speed varies and we don't control it. If this run fails, the realistic choices are a faster paid tier, fewer places at first, or a longer target, all of which are Phil's to decide.
- **A longer deadline means a slower error.** A traveller whose search fails waits up to 0.7 s longer to be told.
- **Bare amounts carry less context for the model,** which could affect price quality. The price check above looks for this.

## Dependencies
None.

## Size
Under 200 lines plus tests. One PR.

## Approval request
Phil, merging this PR approves **T0033 spec v3**: the 4,700 ms deadline, the compact list format, and one repeat live run of at most **$0.10** with your existing key. It does not approve deployment, a higher price or any limit change.
