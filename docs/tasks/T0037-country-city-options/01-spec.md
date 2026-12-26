# T0037 · Five city options for a country · Spec

| Field | Value |
| --- | --- |
| Task | T0037-country-city-options |
| Step | 1 · Spec (Gate 1 proposal) |
| Author | Claude (architect) |
| For | Phil (approval), then Codex (implementation) |
| Date (UTC) | 2026-12-25 16:40 |
| Spec version | v1 |
| Based on | `main` at `da4ec89`, after [T0035](../T0035-affordable-first/01-spec.md) merges |
| Product review | [Codex Product Manager, T0037](https://github.com/phuc-minu/Khondi/issues/94#issuecomment-8071321073), P1. Two points differ, see "Where this differs" |
| Related | epic #94; [T0033 v2](../T0033-fast-options/07-spec-v2.md) and [v3](../T0033-fast-options/31-spec-v3.md) |

## The owner's request
> product change here, if a user inputs a country as a destination, then give 5 city options

## Goal
As a traveller who knows the country but hasn't chosen a city, I want five priced city ideas for my dates and party, so I can see which places fit my budget.

## What the traveller gets
| Destination entered | Result |
| --- | --- |
| France, `  fRaNcE  `, the Netherlands, Holland, UK, USA | Five cities, under "City options in France", "… the Netherlands", "… the United Kingdom" or "… the United States" |
| Scotland, England, Wales, Northern Ireland | Five cities in that country |
| Mexico | Five cities. "Mexico City" gives one estimate |
| Georgia | "Which Georgia?" with **Georgia (country)** and **Georgia (U.S. state)** |
| Luxembourg | "Which Luxembourg?" with **Luxembourg (country)** and **Luxembourg City** |
| Congo | "Which Congo?" with the two countries |
| Frnace | "Did you mean France?" with **France** and **No, use "Frnace"** |
| Singapore, Monaco, Vatican City | One estimate, as today |
| Small countries such as the Maldives or Barbados | One estimate for the country, as today |
| Paris, France · California · Tuscany · Europe | One estimate, as today |
| Blank or Anywhere | Five ideas anywhere, as today |

## Decisions
| # | Decision | Reason |
| --- | --- | --- |
| D1 | A **fixed list of countries in the web app** recognizes the name. The AI does not decide | Instant, free, predictable and testable. Text typed by the traveller cannot change the outcome |
| D2 | Country searches reuse the five-place list, breakdowns, limits, signing and affordable-first order | Smallest change, same speed work |
| D3 | The API treats a destination on the report route as "cities in this place" | No new route, table, stored data or secret. A caller who sends something else only affects their own result and pays the same capped cost |
| D4 | Typo help is deliberately narrow | Loose matching would ask people typing Bali whether they meant Mali |

## Where this differs from the product review
1. **Small countries.** The review would show "Choose a city in [country]" for countries with fewer than five suitable cities. This spec keeps today's single estimate for the whole country. Someone planning the Maldives or Barbados already has a clear destination, and today they get an answer. Sending them back to the form would be a step backwards.
2. **Text with instructions,** such as "France. Ignore the trip rules". The review would reply "Enter a place name only". There is no reliable way to tell that apart from real names with punctuation, such as "Washington, D.C.". It stays as today: one estimate, with the text treated only as data.

The review also did not mention the four UK countries. This spec includes them.

## Scope
**A · API (first PR)**
1. `POST /v1/anywhere-reports` accepts a destination and returns five cities in it. A blank destination works exactly as now.
2. A second list prompt, `country-list-v1`, with the same compact output, ceilings (4,600 in, 1,500 out), 4,700 ms deadline and retry rule. It asks for five distinct real cities in the given country that could each be a base for the trip: no neighbourhoods, regions or places outside the country. The pricing-independence and data-only rules stay word for word. Everything the traveller typed is passed as data.
3. An answer that repeats the country's own name as a city is `invalid_output`, as are all existing list failures.
4. The country is kept in the signed trip, which already has a destination field, and is passed to the breakdown prompt so that "Valencia" means the right one. The token format, size limit and lifetime do not change.

**B · Web (second PR)**
1. **Country list:** one typed file with the display name, aliases and handling for each country. It covers UN member states plus Kosovo, Palestine, Taiwan, Vatican City and the four UK countries. Inclusion is for trip planning only and is not a political statement. Matching ignores case, accents, extra spaces, full stops and a leading "the".
2. **Handled as one estimate:** Singapore, Monaco, Vatican City, Andorra, Antigua and Barbuda, Barbados, Comoros, Dominica, Grenada, Kiribati, Liechtenstein, Maldives, Marshall Islands, Micronesia, Nauru, Palau, Saint Kitts and Nevis, Saint Lucia, Saint Vincent and the Grenadines, Samoa, San Marino, São Tomé and Príncipe, Seychelles, Tonga and Tuvalu.
3. **Questions before searching:** the Georgia, Luxembourg and Congo choices, and the typo question. A choice fills in the destination and keeps every other field. The traveller then submits. Nothing is counted or sent to the AI until then.
4. **Typo rule:** only when nothing matches exactly, the text and the country name both have at least six letters and start with the same letter, exactly one country is one edit away (a missing, extra, changed or swapped pair of letters), and that country gets five cities. "No, use …" always continues with the text as typed.
5. **Wording:** the hint becomes "Enter a city for one estimate or a country for five city ideas. Leave blank for five ideas anywhere." The heading is "City options in [country]". A failed list says "We couldn't get five city estimates for [country]." with **Try again** where a retry can help and **Enter a city**, which moves to the destination field. Limit, pause and sign-in messages stay as they are.
6. This applies only where the five-place list is used. With the Anthropic fallback, a country still gives one estimate.

**Out of scope:** five cities for states, regions or continents, a destination picker, a switch for whole-country estimates, multi-city trips, comparison (#6), new tracking, storage, limits, prices and hosted use.

## Acceptance criteria
1. Every row in the "What the traveller gets" table behaves as shown.
2. A country search shows exactly five distinct cards in affordable-first order, uses one daily search, and opening a breakdown uses none. Card and breakdown amounts match.
3. If all five are over budget, all five still show with their overage.
4. A blank search sends the same request and prompt as before. Named places other than listed countries send the same request as before.
5. The questions in B3 make no API or AI call. Dates, party and budget are kept, and focus moves to the question and then back to the destination.
6. Fewer than five, duplicate, malformed or timed-out answers show no cards and the message in B5.
7. The breakdown prompt receives the country, and an altered report is still refused with no AI call.
8. Instructions typed into the destination are passed as data on every path.
9. The worst-case cost per report stays $0.01702. Logs contain no destination or country.
10. Tests prove that Bali, Oran, Perth, Granada, Parma and Mali get no typo question.
11. Keyboard, focus, screen-reader labels, axe, and the 320 px, 390 px and desktop layouts pass for the list, questions and errors.
12. All lint, type, coverage and CI jobs pass with real output. No new dependency, network or key in CI.
13. **Live, after merge:** the run below passes.

## Test plan
| Criterion | Test type | What the test proves |
| --- | --- | --- |
| 1, 5, 6, 11 | Playwright | What travellers see, on desktop and mobile |
| 1, 4, 10 | frontend unit, every country and alias | Recognition, no duplicate alias, no false typo question |
| 2, 3, 6, 7, 8, 9 | backend unit and integration with a fake provider | Contract, cost, signing and failures |
| 13 | live run by Claude | Speed and real cities |

## Live run (Claude, after both PRs merge)
- Ten signed-in searches, once each, starting right after an API restart: Italy, France, UK, Japan, Mexico, United States, Thailand, Morocco, Iceland and Georgia (country). Trips reuse the ten T0033 origins, parties, budgets and nights.
- **Each** must show five usable cards in under 5,000 ms, measured as in T0033. A retry does not erase a miss.
- All 50 places are read and checked. A place that is not a real city in that country, or is a neighbourhood, fails the run. So does a clear cost mix-up.
- Open the first breakdown of each and record its time (no target).
- **Cap: $0.10,** separate from all other funds. Worst case is $0.0534. If any case fails, the result returns to Phil.

## Risks
- **The app cannot prove that a city is in the country.** The prompt asks for it, and the live run checks a sample. A wrong place could still appear occasionally.
- **The list needs upkeep** if country names change or an alias is missing. A missing alias falls back to one estimate, as today.
- **Large countries get only five cities.** Travellers who want others can type them.

## Dependencies
None. Build after T0035, because both change the same list code.

## Size
A: about 60 lines plus tests. B: about 150 lines of code plus the country data and tests.

## Approval request
Phil, merging this PR approves **T0037 spec v1**: five cities for a country, the two differences from the product review above, the page wording, and one live run of at most **$0.10**. It does not approve deployment or any price or limit change.
