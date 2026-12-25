# T0033 · Anywhere web (C) · Claude review and QA · round 2

| Field | Value |
| --- | --- |
| Task | T0033-fast-options |
| Step | 28 · Code review, QA and design review of part C (spec v2 section 7) |
| Author | Claude (code reviewer, senior QA and design reviewer; did not write the code) |
| For | The merging Claude |
| Date (UTC) | 2026-12-25 00:15 |
| PR | #140 (draft) |
| Commit reviewed | 764fac10adf1a9f4a8b7bb4244db5583f96a14c7 |
| Responds to | `27-codex-rework-c-r1.md` |
| Verdict | Code review `APPROVE_FOR_MERGE`; QA `QA_PASS`; design fidelity pass |

Round 1 was posted as [a PR comment](https://github.com/phuc-minu/Khondi/pull/140#issuecomment-8050217024) on `06e577f`.

## Findings
| ID | State | Verified how |
| --- | --- | --- |
| R1 (blocking): results wiped when Clerk finished loading | Closed | An unknown session keeps the request and report, and the first known ID is adopted. Sign-out or another ID clears them. A unit test covers each transition, and a browser test holds Clerk's script until the cards show. The hosted Clerk `e2e` job, which failed 8 cases in round 1, passes |
| R2 (non-blocking): wrong label on a failed card | Closed | The button is now "Close" and returns focus to the card |

No new finding.

## Code review
- Proxies share the session, JSON, body-limit, `no-store` and error handling of `/api/budget`. Timeouts (6 s and 18 s) exceed the API deadlines (4 s and 15 s). Only the two approved paths were added to the matcher.
- The report token stays in React state. Tests check the URL, cookies and both storages.
- The disclaimer with official-source guidance shows on the list (#130 R4).
- Named searches keep their route and view. No dependency, CI or backend change.

## QA results
| Suite | Status | Evidence |
| --- | --- | --- |
| CI on this SHA | PASS | [run 51691330003](https://github.com/phuc-minu/Khondi/actions/runs/51691330003), all nine required checks. The `e2e` job reports 8 passed and 152 passed (keyless, then hosted Clerk with axe) |
| Real API against the web schemas (on `06e577f`, schemas unchanged since) | PASS | Real FastAPI routes with the fixture provider on PostgreSQL 17: the report, five details, `detail_exhausted` and `report_invalid` are all accepted |
| Unit tests and types (on `06e577f`) | PASS | 139 passed; `tsc` clean |

## Design fidelity
I checked the list, breakdown and expired state at 1280 px and 390 px. Type, colour, spacing, cards and buttons follow the existing T0017 shell, with no overflow. The screenshots predate the "Close" label.

## Not proven
The five-second target and live model output. They need the separately authorized run (spec v2 section 8), and T0033 is not complete until then.
