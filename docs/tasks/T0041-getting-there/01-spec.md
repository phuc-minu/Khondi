# T0041 · Say clearly whether getting there is included · Spec

| Field | Value |
| --- | --- |
| Task | T0041-getting-there |
| Step | 1 · Spec (Gate 1 proposal) |
| Author | Claude (architect) |
| For | Phil (approval), then Codex (implementation) |
| Date (UTC) | 2026-12-31 14:56 |
| Spec version | v1 |
| Based on | `main` at `9135088` |
| Product review | [Codex Product Manager, #169](https://github.com/phuc-minu/Khondi/issues/169#issuecomment-8257265822), P1. Three points differ, see "Where this differs" |
| Related | #169, epic #94; [T0040 spec](../T0040-believable-prices/01-spec.md) and its [live run](../T0040-believable-prices/08-live-run.md) |

## Goal
As a traveller comparing places, I want each breakdown to say one clear thing about the cost of getting there, so I can trust the total.

## The problem
In the T0040 live run, the Toledo breakdown said its $100 of ground transport included travel to and from Toledo. Under "Not included" it listed "Travel from Detroit to Toledo and return". The AI also labelled the whole $100 "Local rides and transfers".

The list prompt tells the AI to put the drive under ground transport. The breakdown prompt does not say so, so the AI guesses. Khondi only stores the six amounts, so it cannot prove that the $100 was meant to cover the drive.

## What the traveller gets
The "Basis" text on breakdowns opened from a five-place list:

| Flights | Ground transport | Flights row says | Ground transport row says |
| --- | --- | --- | --- |
| $0 | above $0 | No airfare assumed. | Estimated ground transport for getting there and back by road or rail, and getting around during the trip. |
| above $0 | above $0 | Estimated round-trip airfare for 2 travellers. | Estimated ground transport for the trip, such as transfers and local travel. |
| above $0 | $0 | Estimated round-trip airfare for 2 travellers. | No ground transport costs assumed. |
| $0 | $0 | No airfare assumed. | No ground transport costs assumed. |

The AI's explanation, items, assumptions and exclusions must follow the same rule. If the AI still lists the trip there and back as "not included", the answer is refused and retried once. If that also fails, the traveller sees the existing "We couldn't complete this estimate." with the existing buttons.

## Decisions
| # | Decision | Reason |
| --- | --- | --- |
| D1 | **Khondi writes the Basis text** from the amounts, as in the table | It is the one part of the page Khondi controls fully |
| D2 | **The breakdown prompt gets the same rule** | This is the main fix. Khondi's text alone would leave the AI's text contradicting it |
| D3 | **A narrow check** refuses the exact sentence seen in the live run | It catches the known failure without refusing honest exclusions such as "Airport parking" or "Extra baggage fees" |

## Where this differs from the product review
1. **Short place names.** The review matches the full names. The saved place was "Toledo, Ohio" but the AI wrote "Toledo", so the check also matches the name before the comma.
2. **Trips by air.** The check also applies when flights are above $0, because the airfare is round-trip.
3. **Live check size.** The review suggests three breakdowns. The problem appeared in one of the two $0-flight breakdowns opened, so three would say little. This spec opens ten.

## Scope
**API only**
1. **Basis text** in `write_detail_basis`, as in the table. Other rows and singular/plural stay as they are.
2. **Breakdown prompt** (`anywhere-detail`, new version):
   - With $0 flights, Local transport covers the round trip by road or rail as well as local travel.
   - With flights, the airfare covers the round trip, and Local transport covers transfers and local travel.
   - Never list the round trip as excluded, and never label an amount as local-only when it also covers getting there. One combined item is fine. Do not invent a split.
   - All existing rules stay.
3. **The check**, before a breakdown is returned: refuse it if any "not included" entry reads "Travel from [origin] to [destination] and return" and flights or ground transport is above $0. Ignore case, extra spaces and end punctuation. Each place matches by its full name or the part before the comma. A refusal is an incomplete answer, with the existing retry and time rules.
4. **Log** each refusal with a fixed reason code and count. No trip text, places or amounts.

**Size limit.** The longest valid breakdown request measures 4,541 against the 4,600 ceiling, so about 59 bytes are free. The new prompt must shorten existing wording to fit. The ceiling must not rise. If the rule cannot fit, Codex stops and reports it.

**Out of scope:** list prompts, which places are suggested (#170), single named estimates, card amounts, order, limits, attempts, time limits and page layout.

## Acceptance criteria
1. The recorded Toledo answer is refused. A corrected one shows $0 flights, $100 ground transport and the same $1,790 total.
2. Each row of the table above shows the right text, on blank and country lists.
3. The check matches "Toledo" and "Toledo, Ohio", in any case and with or without a full stop. It does not refuse "Optional train upgrade", "Airport parking beyond the allowance", "Extra baggage fees", or travel between two other places.
4. A refused answer followed by a good one shows the good one. Two refused answers, or too little time to retry, show the existing message, keep the cards and form entries, and show no partial breakdown.
5. Amounts, totals and the over or under status still match the card.
6. Input and output ceilings, two attempts, the 15-second deadline and the worst-case cost are unchanged. A test proves the longest valid input still fits.
7. At 320 px, 390 px and desktop widths the longer text wraps with no sideways scrolling. Keyboard, focus and axe checks pass.
8. All lint, type, coverage and CI jobs pass with real output. No new dependency or migration.
9. **Live, after merge:** the run below passes.

## Test plan
| Criterion | Test type | What the test proves |
| --- | --- | --- |
| 1–6 | backend unit and integration with a fake provider | Wording, refusals, honest exclusions, retries and size |
| 7 | Playwright with a fake API | What travellers see |
| 9 | live run by Claude | Whether the AI really follows the rule |

## Live run (Claude, after merge)
Four signed-in searches, once each, for October 2027. Then breakdowns of the cards in the order shown:

| Search | Budget | Breakdowns |
| --- | ---: | ---: |
| Detroit, 4 adults and 4 children, 1 night | $100 | first 3 |
| Miami, 2 adults, 2 nights | $400 | first 3 |
| New York, 2 adults, 2 nights | $800 | first 3 |
| Miami to Morocco, 2 adults, 2 nights | $400 | first 1 |

The run passes if all ten breakdowns open and match their card, and I find none that says getting there is both included and not included, or that labels the whole amount local-only when it covers the round trip. I will report refusals, attempts and times, and how many of the ten had $0 flights.

**Cap: $0.04.** Worst case is $0.0389: 4 lists at $0.00242 and 10 breakdowns at $0.00292, with every call retried. If the run fails, the result returns to Phil.

## Dependencies
None. Ships separately from #170.

## Risks
- **A contradiction in other words can still get through.** The check knows one sentence. The prompt has to do the rest.
- **The wording states an assumption, not proof.** Khondi asked the AI to price the drive there, but cannot confirm that it did.
- **Refusals can cause errors.** Two refused answers mean no breakdown for that card. The live run measures this.

## Size
About 40 lines plus tests. One PR.

## Approval request
Phil, merging this PR approves **T0041 spec v1**: the wording above, the new AI instruction, the narrow check, the three differences from the product review, and one live run of at most **$0.04**. It does not approve any deployment, or any limit or price change.
