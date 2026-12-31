# T0045 · Country question focus race · Claude review and merge record

| Field | Value |
| --- | --- |
| Task | T0045-flaky-country-test |
| Step | 4 · Code review, QA and merge gate |
| Author | Claude (wrote none of this code) |
| Date (UTC) | 2026-12-31 17:14 |
| PR | #188 |
| Commit reviewed | `7e372e72a35e91eda5f821ffc6b6a0ad9c20a470` (`0be58b2` with `main` merged in) |
| Responds to | [03-codex-handoff.md](03-codex-handoff.md) |
| Issues | Refs #181 |
| Verdict | `APPROVE_FOR_MERGE`, once every required check is green on the final head |

## Review
No finding. The change is to one test file. A helper clicks "Change trip details" and waits for the origin field to have focus, and all nine places in `anywhere.spec.ts` use it. No assertion, timeout, retry or application code changed.

It targets the cause seen in the failure recording: the page moves focus to the origin field on the next animation frame, while the test was already typing a destination, so the origin became "ChicagoLuxembourg".

## QA
| Check | Result |
| --- | --- |
| [`e2e` on `0be58b2`](https://github.com/phuc-minu/Khondi/actions/runs/53003827701/job/164116887064) | 184 passed, no retry and no flaky test reported |
| Luxembourg and Trinidad, the two that failed before | Passed on desktop and mobile |
| Other tests that use the helper | Passed |
| Changes from `main` since then | Docs, the web image's `public` folder (#185) and its stack test. `anywhere.spec.ts` is unchanged |

Not proven: one clean run does not show that a random failure is gone. If it returns, #181 reopens.

## Merge gate
| # | Item | Holds |
| --- | --- | --- |
| 1 | Approved scope: a test fix for #181, no user-visible change | yes |
| 2, 3 | Independent Claude review and QA on the reviewed SHA | yes, with `e2e` repeated on the final head |
| 4 | Design | n/a |
| 5 | Codex cross-check: Claude wrote no code | n/a |
| 6 | Required checks green on the head, up to date | to confirm at merge |
| 7 | No open finding or thread | yes |
| 8 | Hard boundary untouched | yes |
| 9 | `Refs` only | yes |

After the reviewed commit, only this file and this task's INDEX row change.
