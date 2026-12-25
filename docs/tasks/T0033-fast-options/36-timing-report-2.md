# T0033 · Five usable destinations in under five seconds · Repeat live timing report

| Field | Value |
| --- | --- |
| Task | T0033-fast-options |
| Step | 36 · Repeat live timing run (spec v3) |
| Author | Claude (Senior QA) |
| For | Phil |
| Date (UTC) | 2026-12-25, 16:25 to 16:26 |
| Code | `main` at `16f1041`, images rebuilt locally |
| Authorization | [Spec v3](31-spec-v3.md), approved through #143, and Phil on 2026-12-25: "merge the speed fix when ready and run the repeat test" |
| Verdict | **PASSED: 10 of 10 cases, and no swapped categories** |

## Results
Measured as in the [first run](30-timing-report.md): from the form's submit event until all five cards are painted, enabled and focusable.

| Case | Origin | List (ms) | First run (ms) | First detail (ms) | Output tokens |
| --- | --- | ---: | ---: | ---: | ---: |
| 01 | Chicago | 2,800 | failed | 3,445 | 202 |
| 02 | Atlanta | 3,945 | 3,565 | 4,002 | 215 |
| 03 | Seattle | 2,264 | 3,896 | 4,253 | 230 |
| 04 | Houston | 2,199 | 3,096 | 3,771 | 202 |
| 05 | Boston | 2,327 | 3,456 | 4,233 | 215 |
| 06 | Denver | 2,214 | 3,524 | 3,656 | 219 |
| 07 | Los Angeles | 2,046 | 3,028 | 4,064 | 206 |
| 08 | Miami | 2,053 | 2,696 | 3,721 | 200 |
| 09 | New York | 1,978 | 2,929 | 4,177 | 224 |
| 10 | Anchorage | 2,027 | 2,956 | 3,528 | 207 |

- **Lists:** median 2,207 ms, maximum 3,945 ms. All had five distinct places and keyboard focus on every card. No errors, and every request took one attempt.
- **First detail (no target):** median 3,887 ms, maximum 4,253 ms.
- **Tokens:** lists wrote 200 to 230, against a goal of at most 260 and about 320 before. Detail peaked at 482 in and 634 out.
- **Spend:** $0.004485 on Khondi's ledger, from 8,969 to 13,454 microdollars, with nothing left reserved. The cap was $0.10.

## Price check
All 50 places were read, and screened for zero lodging or food, transport above lodging or food, and other above lodging. None was flagged, and no category looked swapped. The five Miami trips on a $400 budget show $0 flights. All five places are in Florida, so this is consistent with driving there.

Totals ran from 0.52 to 1.25 times the budget, with a median of 0.89. Seven of 50 were within 5% of it. This is an observation only: it does not replace the T0032 comparison, which has not run. Whether the amounts are realistic was not checked against any price source.

## Conduct and limits
- Each case ran once, in order, starting right after an API restart, so the first request counts. No case was retried.
- Same setup as the first run: the project's Clerk test account, headless Chromium 159 at 1280×800, and the local Docker Compose stack on Windows with `gpt-6-luna`.
- Case 02 took 3,945 ms with a normal-sized answer, so the provider's speed still varies. The remaining margin there was about one second.
- Ten cases are a release sample, not a guarantee. Hosted speed is not measured, because nothing is deployed.

## Next
Spec v2 §8 and spec v3 criterion 7 are met, so the T0033 speed target is met. Epic #94 stays open for T0032's comparison, #127 and T0035.

## Raw output
Runner output, with the ledger row (`month|spent|reserved`, microdollars) before and after:

```text
before: 2026-12-01|8969|0
2026-12-25T16:25:13Z
signed in; mode live browser 159.0.8154.6
{"case":"01","origin":"Chicago","http":200,"list_ms":2800,"distinct":5,"keyboard":true,"detail_ms":3445,"pass":true}
{"case":"02","origin":"Atlanta","http":200,"list_ms":3945,"distinct":5,"keyboard":true,"detail_ms":4002,"pass":true}
{"case":"03","origin":"Seattle","http":200,"list_ms":2264,"distinct":5,"keyboard":true,"detail_ms":4253,"pass":true}
{"case":"04","origin":"Houston","http":200,"list_ms":2199,"distinct":5,"keyboard":true,"detail_ms":3771,"pass":true}
{"case":"05","origin":"Boston","http":200,"list_ms":2327,"distinct":5,"keyboard":true,"detail_ms":4233,"pass":true}
{"case":"06","origin":"Denver","http":200,"list_ms":2214,"distinct":5,"keyboard":true,"detail_ms":3656,"pass":true}
{"case":"07","origin":"Los Angeles","http":200,"list_ms":2046,"distinct":5,"keyboard":true,"detail_ms":4064,"pass":true}
{"case":"08","origin":"Miami","http":200,"list_ms":2053,"distinct":5,"keyboard":true,"detail_ms":3721,"pass":true}
{"case":"09","origin":"New York","http":200,"list_ms":1978,"distinct":5,"keyboard":true,"detail_ms":4177,"pass":true}
{"case":"10","origin":"Anchorage","http":200,"list_ms":2027,"distinct":5,"keyboard":true,"detail_ms":3528,"pass":true}
{"passed":10,"of":10,"median":2206.5,"max":3945,"posts":{"list":10,"detail":10}}
PRICES 01 budget 3000 nights 4 party 2
  Detroit, Michigan | 300 | 500 | 400 | 180 | 300 | 250
  Nashville, Tennessee | 400 | 650 | 500 | 180 | 350 | 250
  Washington, D.C. | 450 | 700 | 500 | 180 | 250 | 250
  Toronto, Canada | 500 | 750 | 550 | 220 | 350 | 300
  New Orleans, Louisiana | 550 | 800 | 600 | 180 | 350 | 300
PRICES 02 budget 1500 nights 3 party 2
  New Orleans, Louisiana | 340 | 480 | 240 | 90 | 180 | 100
  Nashville, Tennessee | 280 | 510 | 240 | 100 | 180 | 100
  Savannah, Georgia | 300 | 510 | 240 | 110 | 150 | 100
  Orlando, Florida | 300 | 480 | 240 | 100 | 170 | 100
  Charlotte, North Carolina | 300 | 450 | 240 | 100 | 160 | 100
PRICES 03 budget 8000 nights 7 party 6
  Vancouver, Canada | 1800 | 2200 | 1800 | 450 | 900 | 500
  Portland, Oregon | 900 | 2100 | 1800 | 500 | 850 | 500
  San Diego, California | 1800 | 2800 | 2200 | 650 | 1200 | 600
  Las Vegas, Nevada | 1500 | 2000 | 2100 | 550 | 1100 | 600
  Calgary, Canada | 2100 | 2300 | 1900 | 500 | 1000 | 550
PRICES 04 budget 800 nights 3 party 1
  San Antonio, Texas | 120 | 330 | 150 | 65 | 90 | 45
  Austin, Texas | 130 | 360 | 165 | 70 | 100 | 45
  New Orleans, Louisiana | 180 | 390 | 170 | 75 | 120 | 50
  Dallas, Texas | 150 | 350 | 165 | 75 | 95 | 45
  Oklahoma City, Oklahoma | 230 | 360 | 160 | 85 | 95 | 50
PRICES 05 budget 6000 nights 8 party 2
  Montreal, Canada | 700 | 1200 | 900 | 250 | 500 | 350
  Quebec City, Canada | 750 | 1300 | 900 | 250 | 550 | 350
  Chicago, Illinois | 500 | 1400 | 1000 | 300 | 600 | 400
  Washington, D.C. | 450 | 1500 | 1000 | 350 | 500 | 400
  Halifax, Canada | 900 | 1400 | 950 | 300 | 600 | 400
PRICES 06 budget 2500 nights 5 party 2
  Colorado Springs, Colorado | 120 | 700 | 450 | 180 | 250 | 250
  Santa Fe, New Mexico | 250 | 750 | 500 | 160 | 300 | 250
  Albuquerque, New Mexico | 300 | 700 | 450 | 180 | 250 | 250
  Kansas City, Missouri | 350 | 700 | 500 | 180 | 250 | 250
  Omaha, Nebraska | 300 | 650 | 450 | 160 | 250 | 250
PRICES 07 budget 5000 nights 6 party 4
  Las Vegas, Nevada | 900 | 1050 | 1100 | 320 | 800 | 400
  Phoenix, Arizona | 850 | 1050 | 1150 | 450 | 750 | 400
  San Diego, California | 500 | 1450 | 1450 | 400 | 850 | 450
  San Francisco, California | 500 | 1650 | 1450 | 450 | 700 | 400
  Sacramento, California | 500 | 1050 | 1200 | 350 | 650 | 400
PRICES 08 budget 400 nights 2 party 2
  Key Largo, Florida | 0 | 220 | 100 | 60 | 40 | 40
  Fort Lauderdale, Florida | 0 | 200 | 100 | 50 | 40 | 40
  West Palm Beach, Florida | 0 | 220 | 100 | 50 | 40 | 40
  Naples, Florida | 0 | 240 | 100 | 70 | 40 | 40
  Orlando, Florida | 0 | 220 | 120 | 70 | 40 | 50
PRICES 09 budget 10000 nights 10 party 2
  Montreal, Canada | 700 | 1800 | 1100 | 350 | 700 | 500
  Mexico City, Mexico | 1100 | 1700 | 1100 | 350 | 700 | 500
  San Juan, Puerto Rico | 900 | 2200 | 1300 | 450 | 800 | 550
  Lisbon, Portugal | 1500 | 2200 | 1300 | 400 | 800 | 600
  New Orleans, Louisiana | 500 | 1900 | 1300 | 350 | 750 | 500
PRICES 10 budget 4500 nights 6 party 2
  Seattle, Washington | 700 | 900 | 600 | 250 | 400 | 350
  Portland, Oregon | 800 | 850 | 550 | 220 | 350 | 350
  Vancouver, British Columbia | 900 | 1050 | 650 | 300 | 450 | 350
  Fairbanks, Alaska | 350 | 850 | 500 | 300 | 500 | 400
  Juneau, Alaska | 500 | 1050 | 600 | 350 | 500 | 400
2026-12-25T16:26:31Z
after: 2026-12-01|13454|0
```

API log lines for the run, cut down to timing, outcome, token and cost fields:

```text
16:25:24.473 anywhere.provider {"prompt_version": "anywhere-list-v2", "provider_ms": 2522.7}
16:25:24.502 estimate.request {"prompt_version": "anywhere-list-v2", "outcome": "ok", "attempts": 1, "input_tokens": 302, "output_tokens": 202, "latency_ms": 2740, "cost_microdollars": 132}
16:25:27.948 anywhere.provider {"prompt_version": "anywhere-detail-v1", "provider_ms": 3305.4}
16:25:27.981 estimate.request {"prompt_version": "anywhere-detail-v1", "outcome": "ok", "attempts": 1, "input_tokens": 480, "output_tokens": 427, "latency_ms": 3390, "cost_microdollars": 262}
16:25:32.530 anywhere.provider {"prompt_version": "anywhere-list-v2", "provider_ms": 3822.0}
16:25:32.561 estimate.request {"prompt_version": "anywhere-list-v2", "outcome": "ok", "attempts": 1, "input_tokens": 302, "output_tokens": 215, "latency_ms": 3913, "cost_microdollars": 138}
16:25:36.559 anywhere.provider {"prompt_version": "anywhere-detail-v1", "provider_ms": 3882.1}
16:25:36.597 estimate.request {"prompt_version": "anywhere-detail-v1", "outcome": "ok", "attempts": 1, "input_tokens": 480, "output_tokens": 519, "latency_ms": 3967, "cost_microdollars": 308}
16:25:39.381 anywhere.provider {"prompt_version": "anywhere-list-v2", "provider_ms": 1998.9}
16:25:39.511 estimate.request {"prompt_version": "anywhere-list-v2", "outcome": "ok", "attempts": 1, "input_tokens": 302, "output_tokens": 230, "latency_ms": 2212, "cost_microdollars": 146}
16:25:43.798 anywhere.provider {"prompt_version": "anywhere-detail-v1", "provider_ms": 4081.2}
16:25:43.818 estimate.request {"prompt_version": "anywhere-detail-v1", "outcome": "ok", "attempts": 1, "input_tokens": 480, "output_tokens": 634, "latency_ms": 4199, "cost_microdollars": 365}
16:25:46.582 anywhere.provider {"prompt_version": "anywhere-list-v2", "provider_ms": 2080.1}
16:25:46.606 estimate.request {"prompt_version": "anywhere-list-v2", "outcome": "ok", "attempts": 1, "input_tokens": 301, "output_tokens": 202, "latency_ms": 2163, "cost_microdollars": 132}
16:25:50.357 anywhere.provider {"prompt_version": "anywhere-detail-v1", "provider_ms": 3652.2}
16:25:50.402 estimate.request {"prompt_version": "anywhere-detail-v1", "outcome": "ok", "attempts": 1, "input_tokens": 480, "output_tokens": 467, "latency_ms": 3738, "cost_microdollars": 282}
16:25:53.471 anywhere.provider {"prompt_version": "anywhere-list-v2", "provider_ms": 2127.0}
16:25:53.531 estimate.request {"prompt_version": "anywhere-list-v2", "outcome": "ok", "attempts": 1, "input_tokens": 302, "output_tokens": 215, "latency_ms": 2273, "cost_microdollars": 138}
16:25:57.771 anywhere.provider {"prompt_version": "anywhere-detail-v1", "provider_ms": 4089.9}
16:25:57.818 estimate.request {"prompt_version": "anywhere-detail-v1", "outcome": "ok", "attempts": 1, "input_tokens": 480, "output_tokens": 539, "latency_ms": 4188, "cost_microdollars": 318}
16:26:00.638 anywhere.provider {"prompt_version": "anywhere-list-v2", "provider_ms": 1994.6}
16:26:00.688 estimate.request {"prompt_version": "anywhere-list-v2", "outcome": "ok", "attempts": 1, "input_tokens": 302, "output_tokens": 219, "latency_ms": 2177, "cost_microdollars": 140}
16:26:04.318 anywhere.provider {"prompt_version": "anywhere-detail-v1", "provider_ms": 3489.5}
16:26:04.371 estimate.request {"prompt_version": "anywhere-detail-v1", "outcome": "ok", "attempts": 1, "input_tokens": 480, "output_tokens": 491, "latency_ms": 3612, "cost_microdollars": 294}
16:26:07.033 anywhere.provider {"prompt_version": "anywhere-list-v2", "provider_ms": 1866.0}
16:26:07.088 estimate.request {"prompt_version": "anywhere-list-v2", "outcome": "ok", "attempts": 1, "input_tokens": 303, "output_tokens": 206, "latency_ms": 2011, "cost_microdollars": 134}
16:26:11.117 anywhere.provider {"prompt_version": "anywhere-detail-v1", "provider_ms": 3902.0}
16:26:11.181 estimate.request {"prompt_version": "anywhere-detail-v1", "outcome": "ok", "attempts": 1, "input_tokens": 481, "output_tokens": 538, "latency_ms": 4021, "cost_microdollars": 318}
16:26:13.983 anywhere.provider {"prompt_version": "anywhere-list-v2", "provider_ms": 1691.1}
16:26:14.009 estimate.request {"prompt_version": "anywhere-list-v2", "outcome": "ok", "attempts": 1, "input_tokens": 301, "output_tokens": 200, "latency_ms": 1956, "cost_microdollars": 131}
16:26:17.710 anywhere.provider {"prompt_version": "anywhere-detail-v1", "provider_ms": 3604.0}
16:26:17.753 estimate.request {"prompt_version": "anywhere-detail-v1", "outcome": "ok", "attempts": 1, "input_tokens": 479, "output_tokens": 531, "latency_ms": 3689, "cost_microdollars": 314}
16:26:20.361 anywhere.provider {"prompt_version": "anywhere-list-v2", "provider_ms": 1849.0}
16:26:20.390 estimate.request {"prompt_version": "anywhere-list-v2", "outcome": "ok", "attempts": 1, "input_tokens": 303, "output_tokens": 224, "latency_ms": 1945, "cost_microdollars": 143}
16:26:24.525 anywhere.provider {"prompt_version": "anywhere-detail-v1", "provider_ms": 4041.7}
16:26:24.590 estimate.request {"prompt_version": "anywhere-detail-v1", "outcome": "ok", "attempts": 1, "input_tokens": 481, "output_tokens": 596, "latency_ms": 4144, "cost_microdollars": 347}
16:26:27.282 anywhere.provider {"prompt_version": "anywhere-list-v2", "provider_ms": 1770.3}
16:26:27.336 estimate.request {"prompt_version": "anywhere-list-v2", "outcome": "ok", "attempts": 1, "input_tokens": 303, "output_tokens": 207, "latency_ms": 1976, "cost_microdollars": 134}
16:26:30.840 anywhere.provider {"prompt_version": "anywhere-detail-v1", "provider_ms": 3360.1}
16:26:30.901 estimate.request {"prompt_version": "anywhere-detail-v1", "outcome": "ok", "attempts": 1, "input_tokens": 482, "output_tokens": 521, "latency_ms": 3489, "cost_microdollars": 309}
```
