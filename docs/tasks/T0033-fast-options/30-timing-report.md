# T0033 · Five usable destinations in under five seconds · Live timing report

| Field | Value |
| --- | --- |
| Task | T0033-fast-options |
| Step | 30 · Live timing run (spec v2 §8) |
| Author | Claude (Senior QA) |
| For | Phil |
| Date (UTC) | 2026-12-25, 15:11 to 15:13 |
| Code | `main` at `ab05fba` (run on the locally built images) |
| Authorization | Phil, 2026-12-25, in the working session: "run the speed test, $0.10 cap approved" |
| Verdict | **FAILED: 9 of 10 cases passed. T0033 is not complete** |

## Results
Time runs from the form's submit event until all five cards are painted, enabled and focusable. Detail time runs from pressing Enter on the first card until its breakdown is painted.

| Case | Origin | List, browser (ms) | List, provider (ms) | First detail, browser (ms) | Result |
| --- | --- | ---: | ---: | ---: | --- |
| 01 | Chicago | no cards | cut off at 3,863 | not run | **fail**, HTTP 503 `provider_unavailable` |
| 02 | Atlanta | 3,565 | 3,414 | 3,925 | pass |
| 03 | Seattle | 3,896 | 3,783 | 4,205 | pass |
| 04 | Houston | 3,096 | 2,932 | 4,639 | pass |
| 05 | Boston | 3,456 | 3,136 | 4,056 | pass |
| 06 | Denver | 3,524 | 3,401 | 4,111 | pass |
| 07 | Los Angeles | 3,028 | 2,890 | 5,256 | pass |
| 08 | Miami | 2,696 | 2,530 | 3,889 | pass |
| 09 | New York | 2,929 | 2,734 | 3,776 | pass |
| 10 | Anchorage | 2,956 | 2,820 | 4,214 | pass |

- **Completed lists (9):** median 3,096 ms, maximum 3,896 ms. All had five distinct places and keyboard focus on every card.
- **First detail (9, no target):** median 4,111 ms, maximum 5,256 ms.
- **Tokens:** list at most 354 in and 325 out; detail at most 482 in and 655 out. Every completed request took one attempt.
- **Spend:** $0.005803 on Khondi's ledger, from 1,275 to 7,078 microdollars, with nothing left reserved. This includes the full $0.00121 kept for the failed attempt, whose usage was not reported.

## What failed
Case 01 was the first estimate after the API restarted. The API stops at 4,000 ms in total; about 0.14 s was used before the provider call, so the call was cut off after 3,863 ms. The answer might have arrived inside five seconds, but the run cannot show that. A cold provider connection is unlikely to explain much: connections opened from the API container afterwards took a median of 38 ms (10 tries, no AI call).

Cases 02 and 03 took 3,516 and 3,862 ms on the server, so ordinary requests also run close to the limit. Nearly all the time is the provider generating about 320 output tokens. The browser added roughly 40 to 100 ms.

## Conduct and limits
- Signed in as the project's Clerk test account, in headless Chromium 159 at 1280×800, on the local Docker Compose stack on Windows with `gpt-6-luna`.
- The price was re-checked on the vendor's page before the run: $0.10 input and $0.50 output per million tokens.
- The runner stopped after case 01 because it wrongly treated any 503 as a setup error. Cases 02 to 10 were then run once each, about 20 seconds later, without restarting the API. Case 01 was not retried. No case ran twice.
- Docker Desktop had been restarted shortly before the run, and telemetry export was failing in the background because the local collector was off. Neither was tested as a cause.
- Ten cases are a release sample, not a guarantee.
- This run accepted the strict schemas, reasoning effort `none` and the explicit cache mode, which had not been exercised live before.

## Next
Spec v2 §8 returns a failed run to Phil. Raising the server's list deadline, changing the list format or running the test again each need a new approval.
