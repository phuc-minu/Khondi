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

## Raw output
Runner output for the first invocation, with the ledger row (`month|spent|reserved`, microdollars) queried from `estimate_spend` before and after:

```text
before: 2026-12-01|1275|0
2026-12-25T15:11:42Z
signed in; mode live browser 159.0.8154.6
{"case":"01","origin":"Chicago","http":503,"error":"provider_unavailable","pass":false}
first case refused; continuing would only repeat setup errors
{"passed":0,"of":10,"median":null,"posts":{"list":1,"detail":0}}
after: 2026-12-01|2485|0
```

Second invocation, cases 02 to 10. The changes to the runner were to skip case 01, not stop on a 503, record the error reason, and allow at most nine list and nine detail requests:

```text
2026-12-25T15:12:16Z
signed in; mode live browser 159.0.8154.6
{"case":"02","origin":"Atlanta","http":200,"list_ms":3565,"distinct":5,"keyboard":true,"detail_ms":3925,"pass":true}
{"case":"03","origin":"Seattle","http":200,"list_ms":3896,"distinct":5,"keyboard":true,"detail_ms":4205,"pass":true}
{"case":"04","origin":"Houston","http":200,"list_ms":3096,"distinct":5,"keyboard":true,"detail_ms":4639,"pass":true}
{"case":"05","origin":"Boston","http":200,"list_ms":3456,"distinct":5,"keyboard":true,"detail_ms":4056,"pass":true}
{"case":"06","origin":"Denver","http":200,"list_ms":3524,"distinct":5,"keyboard":true,"detail_ms":4111,"pass":true}
{"case":"07","origin":"Los Angeles","http":200,"list_ms":3028,"distinct":5,"keyboard":true,"detail_ms":5256,"pass":true}
{"case":"08","origin":"Miami","http":200,"list_ms":2696,"distinct":5,"keyboard":true,"detail_ms":3889,"pass":true}
{"case":"09","origin":"New York","http":200,"list_ms":2929,"distinct":5,"keyboard":true,"detail_ms":3776,"pass":true}
{"case":"10","origin":"Anchorage","http":200,"list_ms":2956,"distinct":5,"keyboard":true,"detail_ms":4214,"pass":true}
{"passed":9,"of":10,"median":3096,"max":3896,"posts":{"list":9,"detail":9}}
after: 2026-12-01|7078|0
```

API log lines for the whole run, cut down to timing, outcome, token and cost fields:

```text
15:11:55.314 anywhere.provider {"prompt_version": "anywhere-list-v1", "provider_ms": 3862.7}
15:11:55.364 estimate.request {"prompt_version": "anywhere-list-v1", "outcome": "provider_unavailable", "attempts": 1, "input_tokens": 0, "output_tokens": 0, "latency_ms": 4056, "cost_microdollars": 1210}
15:12:24.462 anywhere.provider {"prompt_version": "anywhere-list-v1", "provider_ms": 3413.5}
15:12:24.507 estimate.request {"prompt_version": "anywhere-list-v1", "outcome": "ok", "attempts": 1, "input_tokens": 353, "output_tokens": 318, "latency_ms": 3516, "cost_microdollars": 195}
15:12:28.438 anywhere.provider {"prompt_version": "anywhere-detail-v1", "provider_ms": 3814.8}
15:12:28.472 estimate.request {"prompt_version": "anywhere-detail-v1", "outcome": "ok", "attempts": 1, "input_tokens": 480, "output_tokens": 508, "latency_ms": 3890, "cost_microdollars": 302}
15:12:32.929 anywhere.provider {"prompt_version": "anywhere-list-v1", "provider_ms": 3782.6}
15:12:32.952 estimate.request {"prompt_version": "anywhere-list-v1", "outcome": "ok", "attempts": 1, "input_tokens": 353, "output_tokens": 323, "latency_ms": 3862, "cost_microdollars": 197}
15:12:37.132 anywhere.provider {"prompt_version": "anywhere-detail-v1", "provider_ms": 4074.5}
15:12:37.173 estimate.request {"prompt_version": "anywhere-detail-v1", "outcome": "ok", "attempts": 1, "input_tokens": 482, "output_tokens": 569, "latency_ms": 4159, "cost_microdollars": 333}
15:12:40.851 anywhere.provider {"prompt_version": "anywhere-list-v1", "provider_ms": 2932.1}
15:12:40.893 estimate.request {"prompt_version": "anywhere-list-v1", "outcome": "ok", "attempts": 1, "input_tokens": 352, "output_tokens": 320, "latency_ms": 3055, "cost_microdollars": 196}
15:12:45.486 anywhere.provider {"prompt_version": "anywhere-detail-v1", "provider_ms": 4483.0}
15:12:45.564 estimate.request {"prompt_version": "anywhere-detail-v1", "outcome": "ok", "attempts": 1, "input_tokens": 480, "output_tokens": 509, "latency_ms": 4608, "cost_microdollars": 303}
15:12:49.669 anywhere.provider {"prompt_version": "anywhere-list-v1", "provider_ms": 3136.4}
15:12:49.696 estimate.request {"prompt_version": "anywhere-list-v1", "outcome": "ok", "attempts": 1, "input_tokens": 353, "output_tokens": 323, "latency_ms": 3386, "cost_microdollars": 197}
15:12:53.754 anywhere.provider {"prompt_version": "anywhere-detail-v1", "provider_ms": 3961.5}
15:12:53.776 estimate.request {"prompt_version": "anywhere-detail-v1", "outcome": "ok", "attempts": 1, "input_tokens": 479, "output_tokens": 455, "latency_ms": 4022, "cost_microdollars": 276}
15:12:57.856 anywhere.provider {"prompt_version": "anywhere-list-v1", "provider_ms": 3400.5}
15:12:57.891 estimate.request {"prompt_version": "anywhere-list-v1", "outcome": "ok", "attempts": 1, "input_tokens": 353, "output_tokens": 325, "latency_ms": 3487, "cost_microdollars": 198}
15:13:02.018 anywhere.provider {"prompt_version": "anywhere-detail-v1", "provider_ms": 3980.0}
15:13:02.043 estimate.request {"prompt_version": "anywhere-detail-v1", "outcome": "ok", "attempts": 1, "input_tokens": 481, "output_tokens": 578, "latency_ms": 4067, "cost_microdollars": 338}
15:13:05.651 anywhere.provider {"prompt_version": "anywhere-list-v1", "provider_ms": 2890.2}
15:13:05.684 estimate.request {"prompt_version": "anywhere-list-v1", "outcome": "ok", "attempts": 1, "input_tokens": 354, "output_tokens": 308, "latency_ms": 2997, "cost_microdollars": 190}
15:13:10.932 anywhere.provider {"prompt_version": "anywhere-detail-v1", "provider_ms": 5160.9}
15:13:10.969 estimate.request {"prompt_version": "anywhere-detail-v1", "outcome": "ok", "attempts": 1, "input_tokens": 479, "output_tokens": 457, "latency_ms": 5235, "cost_microdollars": 277}
15:13:14.310 anywhere.provider {"prompt_version": "anywhere-list-v1", "provider_ms": 2529.9}
15:13:14.334 estimate.request {"prompt_version": "anywhere-list-v1", "outcome": "ok", "attempts": 1, "input_tokens": 352, "output_tokens": 316, "latency_ms": 2658, "cost_microdollars": 194}
15:13:18.199 anywhere.provider {"prompt_version": "anywhere-detail-v1", "provider_ms": 3750.6}
15:13:18.251 estimate.request {"prompt_version": "anywhere-detail-v1", "outcome": "ok", "attempts": 1, "input_tokens": 479, "output_tokens": 655, "latency_ms": 3858, "cost_microdollars": 376}
15:13:21.764 anywhere.provider {"prompt_version": "anywhere-list-v1", "provider_ms": 2734.1}
15:13:21.802 estimate.request {"prompt_version": "anywhere-list-v1", "outcome": "ok", "attempts": 1, "input_tokens": 354, "output_tokens": 319, "latency_ms": 2893, "cost_microdollars": 195}
15:13:25.546 anywhere.provider {"prompt_version": "anywhere-detail-v1", "provider_ms": 3652.2}
15:13:25.592 estimate.request {"prompt_version": "anywhere-detail-v1", "outcome": "ok", "attempts": 1, "input_tokens": 482, "output_tokens": 502, "latency_ms": 3737, "cost_microdollars": 300}
15:13:29.132 anywhere.provider {"prompt_version": "anywhere-list-v1", "provider_ms": 2820.2}
15:13:29.152 estimate.request {"prompt_version": "anywhere-list-v1", "outcome": "ok", "attempts": 1, "input_tokens": 354, "output_tokens": 321, "latency_ms": 2924, "cost_microdollars": 196}
15:13:33.348 anywhere.provider {"prompt_version": "anywhere-detail-v1", "provider_ms": 4092.4}
15:13:33.396 estimate.request {"prompt_version": "anywhere-detail-v1", "outcome": "ok", "attempts": 1, "input_tokens": 480, "output_tokens": 564, "latency_ms": 4181, "cost_microdollars": 330}
```
