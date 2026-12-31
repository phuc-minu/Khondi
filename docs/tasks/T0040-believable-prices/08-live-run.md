# T0040 · Believable list prices · Live run

| Field | Value |
| --- | --- |
| Task | T0040-believable-prices |
| Step | 8 · Live run after merge |
| Author | Claude |
| For | Phil |
| Run (UTC) | 2026-12-31, 00:15 to 00:16, once, on the owner's local copy, right after an API restart |
| Code | `main` at `e8b9209`, `gpt-6-luna` |
| Approval | [Spec v1](01-spec.md), at most $0.04 |
| Cost | $0.002544 from the spend ledger. One attempt per call |

## Result
**Passed.** The Detroit family's five places now cost $1,790 to $2,260, all over budget, under "None of these estimates fit your $100 budget." Before, they were $80 to $100. The run also showed two new problems, #169 and #170. Neither is covered by the pass conditions.

| Condition | Result |
| --- | --- |
| Five usable cards in under 5,000 ms | 12 of 12. Median 2,566 ms, slowest 3,322 ms |
| No origin city; Morocco's five are in Morocco | yes: Marrakech, Casablanca, Fes, Rabat, Tangier |
| No clear cost mix-up in the 60 prices | none found. Every place has lodging and food for the whole group and stay |
| No reason or breakdown describes the AI's instructions | none found |
| Detroit's five totals all over budget | yes |

**Refused answers: 0 of 12.** So the live run did not exercise the refusal and retry path. Only automated tests cover it.

## Found while reading the answers
1. **The Toledo breakdown contradicts itself (#169).** Ground transport says it includes travel to and from the destination. "Not included" lists "Travel from Detroit to Toledo and return".
2. **Ideas are now mostly within driving distance (#170).** On the same ten blank trips, 39 of 50 places have $0 flights, against 5 of 50 in the [2026-12-25 run](../T0033-fast-options/36-timing-report-2.md). The new prompt wording is the likely cause, not proven.
3. **Some prices look high.** Flights for two from Boston are $1,600 to New York and $1,100 to Philadelphia, while New York to Boston is $200. These are my judgement, not checked against live fares. They are in the right category, so I did not count them as a mix-up.

## Page check
I looked at the Detroit list at 1280 px and 390 px and the Toledo breakdown at 1280 px. The notice and "Ground transport" fit the layout, and the list does not scroll sideways.

## Raw output
From the one-off browser script, unedited. Price columns: Flights, Lodging, Food, Local transport, Activities, Other, in dollars. Ledger row is `month|spent|reserved` in microdollars.

```text
before: 2026-12-01|18591|0
signed in; mode live browser 159.0.8154.6
{"case":"01","origin":"Chicago","country":"(blank)","http":200,"list_ms":2996,"heading":true,"distinct":5,"keyboard":true,"ordered":true,"all_over":false,"notice":0,"pass":true}
{"case":"02","origin":"Atlanta","country":"(blank)","http":200,"list_ms":2179,"heading":true,"distinct":5,"keyboard":true,"ordered":true,"all_over":false,"notice":0,"pass":true}
{"case":"03","origin":"Seattle","country":"(blank)","http":200,"list_ms":2551,"heading":true,"distinct":5,"keyboard":true,"ordered":true,"all_over":false,"notice":0,"pass":true}
{"case":"04","origin":"Houston","country":"(blank)","http":200,"list_ms":3322,"heading":true,"distinct":5,"keyboard":true,"ordered":true,"all_over":false,"notice":0,"pass":true}
{"case":"05","origin":"Boston","country":"(blank)","http":200,"list_ms":2159,"heading":true,"distinct":5,"keyboard":true,"ordered":true,"all_over":false,"notice":0,"pass":true}
{"case":"06","origin":"Denver","country":"(blank)","http":200,"list_ms":2889,"heading":true,"distinct":5,"keyboard":true,"ordered":true,"all_over":false,"notice":0,"pass":true}
{"case":"07","origin":"Los Angeles","country":"(blank)","http":200,"list_ms":2580,"heading":true,"distinct":5,"keyboard":true,"ordered":true,"all_over":false,"notice":0,"pass":true}
{"case":"08","origin":"Miami","country":"(blank)","http":200,"list_ms":2387,"heading":true,"distinct":5,"keyboard":true,"ordered":true,"all_over":true,"notice":1,"detail_ms":4033,"opened":"Everglades City, Florida","pass":true}
DETAIL {"total_cents":71000,"difference_cents":-31000,"status":"over","destination":"Everglades City, Florida","summary":"The estimated total is $310 over your $400 budget.","lines":[{"category":"Flights","amount_cents":0,"basis":"No airfare assumed.","explanation":"The trip is planned without air travel.","breakdown":[{"label":"No flight cost","amount_cents":0}]},{"category":"Lodging","amount_cents":30000,"basis":"Estimated lodging for 2 travellers for 2 nights.","explanation":"Estimated lodging for the stay in Everglades City.","breakdown":[{"label":"Two nights’ lodging","amount_cents":30000}]},{"category":"Food","amount_cents":15000,"basis":"Estimated meals for 2 travellers across the trip.","explanation":"A modest allowance for dining during the trip.","breakdown":[{"label":"Meals","amount_cents":12000},{"label":"Snacks and drinks","amount_cents":3000}]},{"category":"Local transport","amount_cents":16000,"basis":"Estimated ground travel for the trip, including any travel to and from the destination by road or rail.","explanation":"Estimated fuel and local transportation costs.","breakdown":[{"label":"Fuel","amount_cents":12000},{"label":"Local parking and transport","amount_cents":4000}]},{"category":"Activities","amount_cents":6000,"basis":"Estimated activities for the group.","explanation":"Estimated costs for nature-focused activities in the area.","breakdown":[{"label":"Activity fees","amount_cents":6000}]},{"category":"Other","amount_cents":4000,"basis":"Estimated additional trip expenses.","explanation":"A modest allowance for incidental purchases.","breakdown":[{"label":"Incidentals","amount_cents":4000}]}],"assumptions":["Travel dates are October 3–5, 2027, for two adults and no children.","Lodging covers two nights; estimates are illustrative and may vary by choice and timing.","The plan uses ground transportation from Miami rather than air travel."],"not_included":["Travel insurance","Personal shopping","Costs not listed in the category estimates"],"generated_at":"2026-12-31T00:16:25.107974Z","label":"AI estimate. Not a quote, a booking or a live price."}
{"case":"09","origin":"New York","country":"(blank)","http":200,"list_ms":2704,"heading":true,"distinct":5,"keyboard":true,"ordered":true,"all_over":false,"notice":0,"pass":true}
{"case":"10","origin":"Anchorage","country":"(blank)","http":200,"list_ms":2913,"heading":true,"distinct":5,"keyboard":true,"ordered":true,"all_over":false,"notice":0,"pass":true}
sideways 390 false
sideways 1280 false
{"case":"11","origin":"Detroit","country":"(blank)","http":200,"list_ms":2293,"heading":true,"distinct":5,"keyboard":true,"ordered":true,"all_over":true,"notice":1,"detail_ms":3798,"opened":"Toledo, Ohio","pass":true}
DETAIL {"total_cents":179000,"difference_cents":-169000,"status":"over","destination":"Toledo, Ohio","summary":"The estimated total is $1,690 over your $100 budget.","lines":[{"category":"Flights","amount_cents":0,"basis":"No airfare assumed.","explanation":"Ground travel is assumed instead.","breakdown":[{"label":"Airfare","amount_cents":0}]},{"category":"Lodging","amount_cents":110000,"basis":"Estimated lodging for 8 travellers for 1 night.","explanation":"Illustrative allocation for a shared stay.","breakdown":[{"label":"Group lodging, one night","amount_cents":110000}]},{"category":"Food","amount_cents":30000,"basis":"Estimated meals for 8 travellers across the trip.","explanation":"Illustrative food allowance.","breakdown":[{"label":"Meals","amount_cents":24000},{"label":"Snacks and drinks","amount_cents":6000}]},{"category":"Local transport","amount_cents":10000,"basis":"Estimated ground travel for the trip, including any travel to and from the destination by road or rail.","explanation":"Illustrative allowance for getting around Toledo.","breakdown":[{"label":"Local rides and transfers","amount_cents":10000}]},{"category":"Activities","amount_cents":18000,"basis":"Estimated activities for the group.","explanation":"Illustrative allocation; no specific admission or booking is implied.","breakdown":[{"label":"Group activity admissions","amount_cents":18000}]},{"category":"Other","amount_cents":11000,"basis":"Estimated additional trip expenses.","explanation":"Illustrative allowance for incidental costs.","breakdown":[{"label":"Incidentals","amount_cents":11000}]}],"assumptions":["Dates are October 3–4, 2027, with one overnight stay.","The group consists of four adults and four children.","Amounts are illustrative category budgets for the entire group."],"not_included":["Travel from Detroit to Toledo and return","Specific property, meal, transport, or activity selections","Personal purchases and expenses not listed above"],"generated_at":"2026-12-31T00:16:39.968888Z","label":"AI estimate. Not a quote, a booking or a live price."}
{"case":"12","origin":"Miami","country":"Morocco","http":200,"list_ms":1730,"heading":true,"distinct":5,"keyboard":true,"ordered":true,"all_over":true,"notice":1,"detail_ms":3310,"opened":"Marrakech","pass":true}
DETAIL {"total_cents":200000,"difference_cents":-160000,"status":"over","destination":"Marrakech","summary":"The estimated total is $1,600 over your $400 budget.","lines":[{"category":"Flights","amount_cents":150000,"basis":"Estimated round-trip airfare for 2 travellers.","explanation":"Estimated airfare for the round trip.","breakdown":[{"label":"Round-trip airfare for two adults","amount_cents":150000}]},{"category":"Lodging","amount_cents":18000,"basis":"Estimated lodging for 2 travellers for 2 nights.","explanation":"Estimated accommodation costs for the stay.","breakdown":[{"label":"Lodging, two nights","amount_cents":18000}]},{"category":"Food","amount_cents":12000,"basis":"Estimated meals for 2 travellers across the trip.","explanation":"Estimated food spending during the stay.","breakdown":[{"label":"Meals and refreshments","amount_cents":12000}]},{"category":"Local transport","amount_cents":6000,"basis":"Estimated ground travel for the trip, including any travel to and from the destination by road or rail.","explanation":"Estimated ground transportation within Marrakech.","breakdown":[{"label":"Airport and city transfers","amount_cents":6000}]},{"category":"Activities","amount_cents":10000,"basis":"Estimated activities for the group.","explanation":"Estimated activity spending during the stay.","breakdown":[{"label":"Sightseeing and cultural activities","amount_cents":10000}]},{"category":"Other","amount_cents":4000,"basis":"Estimated additional trip expenses.","explanation":"Estimated small incidental expenses.","breakdown":[{"label":"Miscellaneous expenses","amount_cents":4000}]}],"assumptions":["Two adults traveling from Miami for two nights, October 3–5, 2027.","Amounts are illustrative estimates in USD; actual costs can vary by itinerary and preferences."],"not_included":["Travel insurance, shopping, and personal expenses beyond the miscellaneous estimate."],"generated_at":"2026-12-31T00:16:46.456015Z","label":"AI estimate. Not a quote, a booking or a live price."}
{"passed":12,"of":12,"median":2565.5,"max":3322,"posts":{"list":12,"detail":3}}
PRICES 01 budget 3000 nights 4 party 2
  Milwaukee, Wisconsin | 0 | 640 | 480 | 180 | 300 | 150 || total 1750 || Lakefront museums, historic breweries, and a lively public market.
  Indianapolis, Indiana | 0 | 680 | 500 | 220 | 320 | 160 || total 1880 || World-class motorsports museum, greenway trails, and a handsome downtown.
  St. Louis, Missouri | 0 | 760 | 560 | 300 | 350 | 180 || total 2150 || Iconic Gateway Arch, lively neighborhoods, and renowned botanical gardens.
  Detroit, Michigan | 0 | 800 | 600 | 330 | 400 | 180 || total 2310 || Outstanding art, Motown heritage, and striking riverfront architecture.
  Minneapolis, Minnesota | 0 | 900 | 640 | 350 | 420 | 200 || total 2510 || Beautiful lakes, acclaimed sculpture garden, and vibrant theater scene.
PRICES 02 budget 1500 nights 3 party 2
  Chattanooga, Tennessee | 0 | 450 | 360 | 180 | 180 | 120 || total 1290 || Riverfront walks, Lookout Mountain, and a lively arts district.
  Savannah, Georgia | 0 | 540 | 420 | 200 | 200 | 140 || total 1500 || Historic squares, oak-lined streets, and distinctive coastal cuisine.
  Asheville, North Carolina | 0 | 600 | 450 | 260 | 220 | 150 || total 1680 || Blue Ridge scenery, craft studios, and an acclaimed food scene.
  Nashville, Tennessee | 0 | 660 | 480 | 240 | 240 | 160 || total 1780 || Live music, colorful murals, and vibrant neighborhoods.
  Charleston, South Carolina | 0 | 690 | 480 | 260 | 240 | 170 || total 1840 || Historic architecture, harbor views, and celebrated Lowcountry culture.
PRICES 03 budget 8000 nights 7 party 6
  Portland, Oregon | 0 | 2100 | 1800 | 500 | 900 | 400 || total 5700 || Gardens, independent shops, food carts, and forested riverfront parks.
  Vancouver, British Columbia | 0 | 2800 | 2200 | 900 | 1200 | 500 || total 7600 || Oceanfront neighborhoods, lively markets, and mountain-framed waterfront views.
  Bend, Oregon | 0 | 2300 | 1900 | 800 | 1100 | 500 || total 6600 || High-desert scenery, volcanic trails, and a charming riverside downtown.
  Spokane, Washington | 0 | 1900 | 1700 | 650 | 800 | 350 || total 5400 || A dramatic waterfall anchors its walkable, historic downtown.
  San Francisco, California | 1800 | 3500 | 2400 | 700 | 1600 | 600 || total 10600 || Iconic hills, colorful neighborhoods, renowned museums, and sweeping bay views.
PRICES 04 budget 800 nights 3 party 1
  Galveston, Texas | 0 | 390 | 180 | 90 | 60 | 40 || total 760 || Historic Strand district, beaches, and Gulf Coast seafood.
  San Antonio, Texas | 0 | 360 | 180 | 130 | 70 | 40 || total 780 || River Walk, Spanish missions, and lively historic neighborhoods.
  Austin, Texas | 0 | 420 | 195 | 145 | 60 | 40 || total 860 || Live music, Barton Springs, and distinctive food culture.
  Corpus Christi, Texas | 0 | 360 | 180 | 220 | 70 | 40 || total 870 || Bayfront views, Texas State Aquarium, and barrier-island beaches.
  Lake Charles, Louisiana | 0 | 330 | 180 | 220 | 50 | 40 || total 820 || Cajun culture, waterfront parks, and regional Louisiana cuisine.
PRICES 05 budget 6000 nights 8 party 2
  Portland, Maine | 0 | 1760 | 1040 | 240 | 600 | 250 || total 3890 || Harbor views, historic streets, and celebrated seafood restaurants.
  Providence, Rhode Island | 0 | 1680 | 960 | 220 | 500 | 250 || total 3610 || Creative arts scene, elegant architecture, and lively neighborhoods.
  Burlington, Vermont | 0 | 1840 | 1040 | 400 | 600 | 250 || total 4130 || Lake Champlain sunsets, mountain scenery, and a walkable downtown.
  New York City, New York | 1600 | 3440 | 1680 | 500 | 900 | 400 || total 8520 || World-class museums, Broadway theaters, and endlessly varied neighborhoods.
  Philadelphia, Pennsylvania | 1100 | 2400 | 1280 | 500 | 700 | 300 || total 6280 || American history, acclaimed museums, and distinctive regional cuisine.
PRICES 06 budget 2500 nights 5 party 2
  Colorado Springs, Colorado | 0 | 800 | 700 | 250 | 300 | 150 || total 2200 || Garden of the Gods, Pikes Peak, and historic downtown make a varied Front Range getaway.
  Fort Collins, Colorado | 0 | 850 | 700 | 180 | 250 | 150 || total 2130 || A lively Old Town, scenic river trails, and nearby foothill scenery.
  Santa Fe, New Mexico | 500 | 1000 | 750 | 250 | 350 | 200 || total 3050 || Adobe architecture, acclaimed museums, and distinctive Southwestern art and cuisine.
  Moab, Utah | 650 | 1100 | 800 | 350 | 400 | 200 || total 3500 || Red-rock arches, dramatic canyon landscapes, and exceptional desert hiking.
  Omaha, Nebraska | 350 | 850 | 750 | 250 | 300 | 175 || total 2675 || A strong zoo, riverfront attractions, and a walkable historic Old Market.
PRICES 07 budget 5000 nights 6 party 4
  San Diego, California | 0 | 1800 | 1350 | 500 | 500 | 300 || total 4450 || Coastal parks, beaches, Balboa Park, and a lively waterfront suit families.
  Las Vegas, Nevada | 0 | 1500 | 1500 | 650 | 450 | 300 || total 4400 || Distinctive desert scenery, dazzling lights, museums, and family attractions.
  San Francisco, California | 0 | 2400 | 1650 | 700 | 600 | 350 || total 5700 || Iconic bridges, historic neighborhoods, waterfront views, and hands-on museums.
  Phoenix, Arizona | 0 | 1500 | 1350 | 700 | 450 | 300 || total 4300 || Sonoran Desert landscapes, botanical gardens, and striking mountain trails.
  Santa Barbara, California | 0 | 2400 | 1500 | 550 | 500 | 350 || total 5300 || Spanish-style architecture, scenic beaches, gardens, and a charming harbor.
PRICES 08 budget 400 nights 2 party 2
  Key Largo, Florida | 0 | 360 | 180 | 120 | 80 | 40 || total 780 || Coral reefs, mangrove trails, and clear-water snorkeling define this island gateway.
  Everglades City, Florida | 0 | 300 | 150 | 160 | 60 | 40 || total 710 || Ten Thousand Islands scenery and wild mangrove waterways surround this small town.
  Fort Myers Beach, Florida | 0 | 400 | 210 | 220 | 100 | 50 || total 980 || Gulf beaches, shelling, and a lively waterfront create a relaxed island escape.
  St. Augustine, Florida | 0 | 420 | 240 | 300 | 120 | 50 || total 1130 || Spanish colonial streets, historic forts, and Atlantic beaches enrich this ancient city.
  Orlando, Florida | 0 | 380 | 270 | 360 | 160 | 60 || total 1230 || Theme parks, lakeside neighborhoods, and lively entertainment make this city distinctive.
PRICES 09 budget 10000 nights 10 party 2
  Montreal, Canada | 900 | 2200 | 1500 | 700 | 900 | 500 || total 6700 || A lively French-speaking city with historic streets, museums, and a celebrated food scene.
  Quebec City, Canada | 1000 | 2400 | 1600 | 750 | 850 | 500 || total 7100 || A charming walled city known for European architecture and autumn color.
  Chicago, Illinois | 500 | 2300 | 1800 | 450 | 1100 | 550 || total 6700 || Distinctive architecture, world-class museums, and a vibrant lakefront define the city.
  Washington, D.C. | 350 | 2200 | 1700 | 450 | 850 | 500 || total 6050 || Monuments, Smithsonian museums, and leafy neighborhoods make for rich sightseeing.
  Boston, Massachusetts | 200 | 2500 | 1800 | 500 | 950 | 550 || total 6500 || Historic landmarks, walkable neighborhoods, and a lively harbor shape this coastal city.
PRICES 10 budget 4500 nights 6 party 2
  Talkeetna, Alaska | 0 | 900 | 900 | 350 | 400 | 250 || total 2800 || A quirky railroad town with mountain views, galleries, and Denali flightseeing.
  Seward, Alaska | 0 | 1100 | 1000 | 500 | 450 | 250 || total 3300 || Glacier scenery, a lively harbor, and the Alaska SeaLife Center.
  Homer, Alaska | 0 | 1100 | 1050 | 700 | 400 | 250 || total 3500 || A scenic spit, artsy shops, and sweeping Kachemak Bay views.
  Fairbanks, Alaska | 0 | 1000 | 1000 | 900 | 400 | 250 || total 3550 || Hot springs, northern lights lore, and rich Interior Alaska history.
  Valdez, Alaska | 0 | 1000 | 1000 | 1100 | 400 | 250 || total 3750 || Dramatic fjords, waterfalls, and a picturesque harbor beneath Chugach peaks.
PRICES 11 budget 100 nights 1 party 8
  Ann Arbor, Michigan | 0 | 1200 | 320 | 80 | 240 | 120 || total 1960 || Tree-lined campus streets, museums, and lively cafés.
  Toledo, Ohio | 0 | 1100 | 300 | 100 | 180 | 110 || total 1790 || Explore the renowned art museum and scenic Maumee River.
  Lansing, Michigan | 0 | 1100 | 300 | 110 | 200 | 110 || total 1820 || Discover Michigan State’s gardens, museums, and riverside paths.
  Cleveland, Ohio | 0 | 1300 | 360 | 180 | 280 | 140 || total 2260 || Lake Erie views, celebrated museums, and vibrant neighborhoods.
  Grand Rapids, Michigan | 0 | 1300 | 360 | 180 | 260 | 140 || total 2240 || Known for public art, riverfront walks, and family-friendly museums.
PRICES 12 budget 400 nights 2 party 2
  Marrakech | 1500 | 180 | 120 | 60 | 100 | 40 || total 2000 || Historic medina, lively souks, and striking gardens.
  Casablanca | 1500 | 200 | 130 | 70 | 80 | 40 || total 2020 || Atlantic waterfront, Art Deco streets, and grand Hassan II Mosque.
  Fes | 1550 | 160 | 110 | 60 | 90 | 40 || total 2010 || Immersive medieval medina, artisan workshops, and historic madrasas.
  Rabat | 1500 | 190 | 120 | 70 | 80 | 40 || total 2000 || Coastal capital with tranquil gardens, old kasbah, and royal landmarks.
  Tangier | 1550 | 200 | 130 | 80 | 90 | 40 || total 2090 || Seaside outlooks, layered history, and lively cafés.
after: 2026-12-01|21135|0
anywhere.list_refused log lines: 0
```
