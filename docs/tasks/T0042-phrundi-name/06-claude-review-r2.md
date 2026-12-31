# T0042 · Show the name Phrundi · Claude review and QA · round 2

| Field | Value |
| --- | --- |
| Task | T0042-phrundi-name |
| Step | 6 · Code review, QA and design check, round 2 |
| Author | Claude (wrote the spec, none of this code) |
| For | Claude merge gate |
| Date (UTC) | 2026-12-31 16:34 |
| PR | #178 |
| Commit reviewed | `9d49691d295c0885793696fb80be80bfa22cf07c` |
| Responds to | [05-codex-rework-r1.md](05-codex-rework-r1.md) |
| Verdict | `APPROVE_FOR_MERGE`, once every required check is green on the final head |

## Findings
| ID | Blocking | Outcome |
| --- | --- | --- |
| R1 | yes | Fixed. The test now opens `/login` and `/login/create`. In the published `@clerk/ui` 1.48.0 package, `create` holds the sign-up steps of the combined flow. Every earlier assertion is kept and now runs on both screens |
| R2 | no | Tracked in #181. It did not recur in the run below |

No new finding. The reviewed commit is Codex's `7159c37` plus `main` at `f5b97da`, which merged without conflict and changed only backend and docs files.

## QA
| Check | Result |
| --- | --- |
| All nine required checks on `7159c37` | [passed](https://github.com/phuc-minu/Khondi/actions/runs/52997882742): 184 browser tests passed, none failed or flaky |
| Clerk logo and colour test | passed on desktop and mobile |
| Old name in `frontend/src` and `frontend/public` | none, by search |
| Production build of the reviewed commit | built and served by me without keys |
| About at 320 and 1280 px, sample trip at 1280 px, "Sign-in is not configured" at 320 px | Phrundi titles, no "Khondi" in the page source, no sideways scrolling |

## Design check
I looked at About at 320 and 1280 px, and at the sign-in card at 320 px from the earlier CI run. The P reads clearly, the colours match the site, and the brand and Menu fit on one row. The other pages are covered by tests, not by eye.

## Acceptance criteria
1–8 pass, subject to CI on the final head. 9: Phil renamed the Clerk application before this merge, and Clerk's settings read "Phrundi" at 16:24 UTC. The sign-in screen check and Phil's email check follow the merge.
