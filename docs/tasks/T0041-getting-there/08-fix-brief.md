# T0041 · Getting there · Fix brief after the failed live run

| Field | Value |
| --- | --- |
| Task | T0041-getting-there |
| Step | 8 · Fix brief, round 2 |
| Author | Claude |
| For | Codex |
| Date (UTC) | 2026-12-31 |
| Responds to | [Live run](07-live-run.md): Fes refused twice, cause unknown |
| Approval | Phil, in chat on 2026-12-31, answering "yes" to: "a small T0041 fix and a second live run, again capped at $0.04 [...] log why an answer is refused, tell the AI to copy the place name exactly, and stop the phrase 'not local-only' appearing in breakdowns. The new run would include more country and flight trips." |

## Changes
1. **Log why a breakdown is refused.** Each refused breakdown answer logs `anywhere.detail_refused` once, with a fixed `reason` code. Tell apart at least: unusable or badly formed output, items that do not add up, wrong categories, changed place name, changed amounts, and the existing `round_trip_excluded`. Log codes only: never the answer, place names, amounts, trip details, account, or validation error text, which can quote the answer.
2. **Copy the place name exactly.** The breakdown instruction says to copy the destination exactly as given and not to add the country or anything else.
3. **Stop the leaked phrase.** Reword the instruction so it no longer gives the AI "local-only" to repeat. Combined costs must still be described as covering the round trip and getting around.

Raise the prompt version to `anywhere-detail-v4`.

## Must not change
- The rules that accept or refuse an answer. This fix logs refusals. It does not relax or add any.
- Input ceiling 4,600, output ceiling 2,000, two attempts, 15 seconds, and the worst-case cost. About 26 bytes are free, so shorten other wording to fit. If it cannot fit, stop and report.
- The complete `_DATA_ONLY` sentence at the start of the instruction, and every rule the instruction has now.
- List prompts, API responses, page text and layout. No new dependency or migration.

## Acceptance criteria
1. A test for each reason shows the right code, logged once per refused answer. Two refused answers log two.
2. A test proves the log record holds none of the refused answer's text, place or amounts.
3. An accepted answer logs no refusal. Timeouts and provider outages are not logged as refusals.
4. "Fes, Morocco" for a "Fes" card is still refused, with the place-name code. A refusal followed by a good answer still shows the good one.
5. Prompt tests cover the version, the exact-copy rule, the absence of "local-only", and the size limit for the longest valid input.
6. All nine required CI checks pass.

## Second live run (Claude, after merge)
Signed in, once each, October 2027. Breakdowns in the order shown:

| Search | Budget | Breakdowns |
| --- | ---: | ---: |
| Miami to Morocco, 2 adults, 2 nights | $400 | first 3 |
| New York to Italy, 2 adults, 5 nights | $4,000 | first 3 |
| Detroit to Canada, 2 adults, 2 nights | $800 | first 3 |
| Detroit, blank, 4 adults and 4 children, 1 night | $100 | first 1 |

It passes under the same conditions as the [first run](01-spec.md), and if no breakdown contains "local-only". **Cap: $0.04.** Worst case is $0.0389: 4 lists at $0.00242 and 10 breakdowns at $0.00292. If it fails, the result returns to Phil.
