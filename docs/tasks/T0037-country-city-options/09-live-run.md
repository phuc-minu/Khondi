# T0037 · Five city options for a country · Live run

| Field | Value |
| --- | --- |
| Task | T0037-country-city-options |
| Step | 09 · Live run |
| Author | Claude (senior QA) |
| For | Phil |
| Run (UTC) | 2026-12-26 16:54 to 16:55 |
| Commit | `6a6939f`, local stack, API restarted immediately before |
| Approval | [Spec v1](01-spec.md), approved with #149. Cap $0.10 |
| Result | **PASS, 10 of 10** |

## Result
| Measure | Limit | Result |
| --- | --- | --- |
| Countries with five usable cards | 10 of 10 | 10 of 10 |
| Time to five cards | under 5,000 ms each | median 2,370 ms, slowest 3,328 ms |
| Real cities or towns in the right country | 50 of 50 | 50 of 50 |
| Clear cost mix-ups between categories | 0 | 0 |
| Correct heading, affordable-first order, keyboard reachable | 10 of 10 | 10 of 10 |
| First breakdown | no target | median 3899 ms, slowest 4,799 ms |
| Cost | $0.10 | $0.004368 |

There were 20 AI calls, ten lists and ten breakdowns, with no retries or failures. Each search was sent once.

## What I checked by reading
- All 50 places are real and in the requested country. Iceland's list includes small towns (Keflavík, Selfoss, Egilsstaðir). Each can be a base for a trip, and Iceland has few larger places.
- The concern from the Part A review did not occur: no breakdown was refused for writing the country after the city name.
- Five trips had all five cities over budget (France, the UK, Japan, Thailand and Morocco). All five still showed, each with its overage. Those budgets are deliberately low for the trip.
- 5 of the 50 totals fall within 5% of the budget. This is an observation, not a pass rule.

This sample covers ten countries. It does not prove every country gives five suitable cities. Prices are AI estimates and were not compared with real fares.

## Method
Ten signed-in searches in headless Chromium against the local site, using the T0033 origins, parties, budgets and nights for trips starting 2027-10-03. Time runs from submitting the form to the frame showing five usable cards. A rehearsal with fake answers ran first and made no AI call. The test account used 10 of its 20 daily searches.

## Raw output
```text
signed in; mode live browser 159.0.8154.6
{"case":"01","origin":"Chicago","country":"Italy","http":200,"list_ms":3328,"heading":true,"distinct":5,"keyboard":true,"ordered":true,"detail_ms":4354,"opened":"Turin","pass":true}
{"case":"02","origin":"Atlanta","country":"France","http":200,"list_ms":2145,"heading":true,"distinct":5,"keyboard":true,"ordered":true,"detail_ms":3941,"opened":"Toulouse","pass":true}
{"case":"03","origin":"Seattle","country":"UK","http":200,"list_ms":2381,"heading":true,"distinct":5,"keyboard":true,"ordered":true,"detail_ms":3857,"opened":"Birmingham","pass":true}
{"case":"04","origin":"Houston","country":"Japan","http":200,"list_ms":2359,"heading":true,"distinct":5,"keyboard":true,"ordered":true,"detail_ms":4295,"opened":"Fukuoka","pass":true}
{"case":"05","origin":"Boston","country":"Mexico","http":200,"list_ms":2414,"heading":true,"distinct":5,"keyboard":true,"ordered":true,"detail_ms":4129,"opened":"Guadalajara","pass":true}
{"case":"06","origin":"Denver","country":"United States","http":200,"list_ms":2328,"heading":true,"distinct":5,"keyboard":true,"ordered":true,"detail_ms":3292,"opened":"Albuquerque","pass":true}
{"case":"07","origin":"Los Angeles","country":"Thailand","http":200,"list_ms":2291,"heading":true,"distinct":5,"keyboard":true,"ordered":true,"detail_ms":4799,"opened":"Bangkok","pass":true}
{"case":"08","origin":"Miami","country":"Morocco","http":200,"list_ms":2431,"heading":true,"distinct":5,"keyboard":true,"ordered":true,"detail_ms":3656,"opened":"Casablanca","pass":true}
{"case":"09","origin":"New York","country":"Iceland","http":200,"list_ms":2546,"heading":true,"distinct":5,"keyboard":true,"ordered":true,"detail_ms":3821,"opened":"Keflavík","pass":true}
{"case":"10","origin":"Anchorage","country":"Georgia (country)","http":200,"list_ms":2277,"heading":true,"distinct":5,"keyboard":true,"ordered":true,"detail_ms":3726,"opened":"Gori","pass":true}
{"passed":10,"of":10,"median":2370,"max":3328,"posts":{"list":10,"detail":10}}
PRICES 01 budget 3000 nights 4 party 2
  Bologna | 1500 | 480 | 340 | 100 | 160 | 180
  Naples | 1600 | 440 | 300 | 100 | 180 | 180
  Turin | 1500 | 460 | 340 | 100 | 170 | 180
  Palermo | 1700 | 420 | 300 | 100 | 170 | 180
  Florence | 1600 | 600 | 380 | 100 | 220 | 180
PRICES 02 budget 1500 nights 3 party 2
  Paris | 1200 | 450 | 240 | 90 | 120 | 100
  Lyon | 1100 | 330 | 210 | 65 | 100 | 90
  Marseille | 1150 | 330 | 200 | 70 | 100 | 90
  Toulouse | 1100 | 310 | 190 | 60 | 90 | 85
  Bordeaux | 1150 | 350 | 210 | 65 | 100 | 90
PRICES 03 budget 8000 nights 7 party 6
  Manchester | 5400 | 1500 | 1250 | 350 | 700 | 500
  Birmingham | 5500 | 1400 | 1200 | 300 | 650 | 450
  Glasgow | 5600 | 1450 | 1200 | 350 | 650 | 450
  Edinburgh | 5700 | 1800 | 1350 | 400 | 850 | 550
  London | 5400 | 2300 | 1600 | 500 | 1000 | 700
PRICES 04 budget 800 nights 3 party 1
  Tokyo | 950 | 330 | 180 | 70 | 100 | 80
  Osaka | 950 | 300 | 170 | 65 | 90 | 75
  Kyoto | 950 | 360 | 180 | 65 | 120 | 80
  Fukuoka | 950 | 270 | 160 | 55 | 80 | 70
  Nagoya | 950 | 280 | 165 | 55 | 80 | 70
PRICES 05 budget 6000 nights 8 party 2
  Mexico City | 1100 | 1200 | 650 | 180 | 450 | 350
  Oaxaca City | 1300 | 1000 | 550 | 120 | 400 | 350
  Guadalajara | 1250 | 950 | 550 | 150 | 350 | 350
  Mérida | 1350 | 1000 | 550 | 180 | 450 | 350
  Puerto Vallarta | 1400 | 1300 | 650 | 200 | 500 | 400
PRICES 06 budget 2500 nights 5 party 2
  Albuquerque | 500 | 600 | 450 | 180 | 250 | 180
  Oklahoma City | 550 | 600 | 450 | 200 | 250 | 180
  Kansas City | 500 | 700 | 500 | 220 | 300 | 180
  Salt Lake City | 450 | 750 | 500 | 220 | 350 | 180
  Tucson | 600 | 650 | 500 | 220 | 300 | 180
PRICES 07 budget 5000 nights 6 party 4
  Bangkok | 3600 | 780 | 480 | 180 | 260 | 300
  Chiang Mai | 4000 | 660 | 400 | 130 | 240 | 280
  Phuket | 4200 | 900 | 520 | 220 | 300 | 350
  Krabi | 4300 | 780 | 460 | 200 | 280 | 320
  Pattaya | 3900 | 700 | 440 | 190 | 260 | 300
PRICES 08 budget 400 nights 2 party 2
  Marrakesh | 1600 | 180 | 100 | 25 | 50 | 40
  Casablanca | 1500 | 160 | 110 | 30 | 40 | 40
  Fes | 1700 | 140 | 90 | 20 | 45 | 35
  Tangier | 1650 | 160 | 100 | 25 | 45 | 35
  Agadir | 1750 | 180 | 110 | 25 | 45 | 35
PRICES 09 budget 10000 nights 10 party 2
  Reykjavík | 1000 | 2200 | 1100 | 350 | 700 | 500
  Akureyri | 1400 | 1900 | 1000 | 450 | 650 | 500
  Keflavík | 1000 | 1800 | 950 | 500 | 500 | 450
  Selfoss | 1100 | 1900 | 1000 | 550 | 600 | 500
  Egilsstaðir | 1500 | 1900 | 1000 | 550 | 600 | 500
PRICES 10 budget 4500 nights 6 party 2
  Tbilisi | 2200 | 780 | 420 | 100 | 300 | 250
  Kutaisi | 2400 | 540 | 340 | 80 | 220 | 180
  Batumi | 2400 | 720 | 400 | 110 | 260 | 220
  Telavi | 2500 | 600 | 360 | 120 | 300 | 220
  Gori | 2400 | 480 | 320 | 90 | 220 | 180
```
