# T0041 · Getting there · Spec v2: Khondi writes the ground transport text

| Field | Value |
| --- | --- |
| Task | T0041-getting-there |
| Step | 13 · Spec change (Gate 1 proposal) |
| Author | Claude (architect) |
| For | Phil (approval), then Codex (implementation) |
| Date (UTC) | 2026-12-31 16:38 |
| Spec version | v2. Adds to [v1](01-spec.md), which stays in force except where this says otherwise |
| Based on | `main` at `f5b97da` |
| Product review | [Codex Product Manager, #169](https://github.com/phuc-minu/Khondi/issues/169#issuecomment-8259798799), P1 |
| Related | #169, epic #94, [second live run](https://github.com/phuc-minu/Khondi/pull/182) |

## Goal
As a traveller comparing places, I want to see where the trip there and back sits in the total, so I do not count it twice or miss it.

## The problem
We changed the AI's instructions twice and it still gets this wrong. In the second live run, Toledo's $70 of ground transport was called "Local transportation" although it also covers the drive. All ten breakdowns repeated a line of our instruction, and for Milan and Rome it was misleading.

## Decided by Phil (2026-12-31)
Khondi writes the ground transport explanation and item name, not the AI.

## What the traveller sees
In the ground transport row of breakdowns opened from a five-place list, blank or country:

| Flights | Ground transport | Explanation | Item |
| --- | --- | --- | --- |
| $0 | above $0 | This is one estimate for both parts of the trip. | Round trip and local travel |
| above $0 | above $0 | Round-trip airfare is listed separately under Flights. | Transfers and local travel |
| any | $0 | Budget separately for any ground travel you may need. | Ground transport |

There is always one item, for the row's full amount. The Basis text above it stays as it is. For Toledo, the row would read:

> **Ground transport, $70.** Estimated ground transport for getting there and back by road or rail, and getting around during the trip.
> This is one estimate for both parts of the trip.
> Round trip and local travel: $70

## Decisions
| # | Decision | Reason |
| --- | --- | --- |
| D1 | **One item, even when the AI splits the amount** | Khondi stores only the total, so it cannot show that a split such as $75 and $25 is real. Travellers lose that detail |
| D2 | **The AI still writes the other rows, the assumptions and "Not included"** | They were not the problem, and rewriting them all is a much bigger change |
| D3 | **Take the leaked sentence out of the instruction** | It is no longer needed once Khondi writes the text |

## Scope
**API only**
1. After an answer is accepted, set the ground transport explanation and its single item from the table, in the same place that writes the Basis text.
2. Breakdown instruction, new version:
   - remove "Say combined costs cover round trip and local travel.";
   - ask that assumptions state trip facts and say nothing about what transport covers;
   - ask that the Flights text describe airfare only.

   Every other rule stays, including which amounts cover the round trip and never listing it as excluded.

**Unchanged:** which answers are accepted or refused, refusal logging, amounts, totals, the 4,600 and 2,000 ceilings, two attempts, 15 seconds, page layout and the shape of the API response. If the instruction does not fit, Codex stops and reports it.

**Out of scope:** list instructions (#170), single named estimates, other rows, prices, and any new filter on what the AI writes.

## Acceptance criteria
1. On blank and country lists, all four combinations of zero and above-zero flights and ground transport show the exact text and one item equal to the row amount, also when the AI splits the amount or labels it wrongly.
2. The recorded Toledo, Windsor, Milan and Rome answers from the second run show the new text with unchanged amounts and totals.
3. An answer whose own items do not add up is still refused. Khondi's text never hides a bad answer.
4. All other refusal, retry, error, logging and size tests still pass. A test proves the longest valid input fits.
5. The opened row wraps at 320 px, 390 px and desktop with no sideways scrolling. Keyboard, focus and axe checks pass.
6. All CI jobs pass with real output. No new dependency or migration.
7. **Live, after merge:** the run below passes.

## Test plan
| Criterion | Test type | What the test proves |
| --- | --- | --- |
| 1–4 | backend unit and integration with a fake provider | Text, amounts, refusals and size |
| 5 | Playwright with a fake API | What travellers see |
| 7 | live run by Claude | Whether the whole page is clear |

## Live run (Claude, after merge)
The same four searches and ten breakdowns as [the second run](08-fix-brief.md), once each. I read every row, assumption and exclusion. It passes if:
1. all ten open and match their card;
2. the ground transport text is exactly as in the table;
3. nothing on a page contradicts it: no paid airfare or round trip listed as not included, and no other text saying the round trip is paid for in a different row;
4. no page repeats our instructions about what transport covers;
5. the ten include at least one trip with airfare and one with $0 flights. If not, I report it as incomplete.

**Cap: $0.04.** Worst case is $0.0389, with every call retried. The last run cost $0.003. If it fails, the result returns to Phil.

## Risks
- **The AI can still contradict the row elsewhere**, for example in the assumptions. The existing check knows one sentence. The live run looks for others.
- **The text states what we asked for, not proof.** Khondi asked the AI to price the drive into the row but cannot confirm that it did.

## Size
About 30 lines plus tests. One PR.

## Approval request
Phil, approving this approves **T0041 spec v2**: the text above, one item in place of a split, the two extra lines of AI guidance from the product review, and one live run of at most **$0.04**. It does not approve any deployment, or any limit or price change.
