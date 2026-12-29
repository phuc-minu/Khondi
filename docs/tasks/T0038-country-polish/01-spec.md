# T0038 · Country search polish · Spec

| Field | Value |
| --- | --- |
| Task | T0038-country-polish |
| Step | 1 · Spec (Gate 1 proposal) |
| Author | Claude (architect) |
| For | Phil (approval), then Codex (implementation) |
| Date (UTC) | 2026-12-29 17:27 |
| Spec version | v1 |
| Based on | `main` at `61c689f` |
| Product review | [Codex Product Manager, T0038](https://github.com/phuc-minu/Khondi/issues/153#issuecomment-8193928658), P2. Followed in full |
| Related | #153, epic #94; [T0037 spec v1](../T0037-country-city-options/01-spec.md) |

## Goal
As a traveller who types a country's everyday name, I want five city ideas for the country I mean, so I don't have to know its formal name.

## What the traveller gets
| Destination entered | Today | After |
| --- | --- | --- |
| Britain | One estimate | Five cities, "City options in the United Kingdom" |
| Bosnia, Bosnia & Herzegovina | One estimate | Five cities, "City options in Bosnia and Herzegovina" |
| Trinidad & Tobago | One estimate | Five cities, "City options in Trinidad and Tobago" |
| Republic of Congo, Congo Republic | One estimate | Five cities, "City options in the Republic of the Congo" |
| Democratic Republic of Congo | One estimate | Five cities, "City options in the Democratic Republic of the Congo" |
| Trinidad | One estimate | "Which Trinidad?" with **Trinidad and Tobago** (five cities), and **Trinidad (island)**, **Trinidad, Cuba** and **Trinidad, Colorado** (one estimate each) |
| Macedonia | One estimate | "Which Macedonia?" with **North Macedonia** (five cities) and **Macedonia, Greece** (one estimate) |

**Spacing:** the answer buttons under any question get the form's normal gap above "Leaving from".

## Why Trinidad and Macedonia get a question
Issue #153 asked for five cities for every name. Trinidad is also a city in Cuba and in Colorado, and Macedonia is also a region of Greece. Guessing would give some travellers the wrong country, so this follows the Georgia pattern instead.

## Scope
**In scope**
1. `frontend/src/lib/countries.ts`: add the seven exact aliases in the first five rows above, and the two questions. Matching keeps the existing rules for case, accents, spaces, full stops and a leading "the".
2. The typo question still compares only with full country names, so the new short names create no new "Did you mean" questions.
3. The gap below the question buttons in the budget form, using an existing spacing token, without moving other pages that share the button row style.
4. Tests for the above.

**Out of scope:** the API, prompts, limits, prices, other names, and any change to Georgia, Luxembourg or plain "Congo".

## Acceptance criteria
1. Every row in the table behaves as shown, including with different case, extra spaces and a leading "the".
2. The two new questions make no request and count no search. A choice fills the destination and keeps every other field. The next submit does not ask again.
3. Typing a choice directly, such as "Trinidad, Cuba", gives the same result as choosing it.
4. Unchanged: Georgia, Luxembourg and Congo questions; "Frnace" asks about France; "Britan" gives one estimate; Mexico City, California and blank searches.
5. No alias or question name is listed twice.
6. A failed country search shows the existing message with the full country name. With the single-estimate fallback, these names give one estimate with no question.
7. At 320 px, 390 px and desktop widths, the space between the last question button and "Leaving from" equals the gap between form rows, with no sideways scrolling. Checked on "Which Georgia?" and "Which Trinidad?".
8. The question heading gets focus, Tab, Enter and Space work, focus returns to the destination, and axe passes.
9. All lint, type, coverage and CI jobs pass with real output.

## Test plan
| Criterion | Test type | What the test proves |
| --- | --- | --- |
| 1, 3, 4, 5 | frontend unit | Each name goes to the right place, with no clashes |
| 1, 2, 4, 6, 7, 8 | Playwright with a fake API | What travellers see, on desktop and mobile |

No live run is needed: the API receives the same full country names as before.

## Dependencies
None.

## Risks
A traveller who means another Trinidad, such as the one in Bolivia, types it in full. That gives one estimate, as today.

## Size
About 20 lines plus tests. One PR.

## Approval request
Phil, merging this PR approves **T0038 spec v1**. It does not approve any deployment, paid run or limit change.
