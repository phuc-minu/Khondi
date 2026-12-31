# T0041 · Getting there · Claude review, QA and merge record for spec v2

| Field | Value |
| --- | --- |
| Task | T0041-getting-there |
| Step | 16 · Code review, QA and merge gate |
| Author | Claude (wrote none of this code) |
| Date (UTC) | 2026-12-31 18:02 |
| PR | #189 |
| Commit reviewed | `4c7beb58007d9bda2a187e185c7639822f5a4915` (`7654698` with `main` merged in, docs only) |
| Responds to | [15-codex-handoff.md](15-codex-handoff.md) |
| Issues | Refs #169 |
| Verdict | `APPROVE_FOR_MERGE`, once every required check is green on the final head |

## Review
No blocking finding.

- The three explanations and item names match the table in [spec v2](13-spec-v2.md) word for word. There is one item, for the row's full amount.
- They are written in `write_detail_basis`, which has one caller: list breakdowns, after the answer is accepted. Single named estimates are untouched, and a bad answer is still refused.
- The instruction drops the leaked sentence and adds the two requested guides. The other rules are unchanged.
- The longest input is exactly 4,600 of 4,600. There is no room left, so any later addition must remove something.

## QA
| Check | Result |
| --- | --- |
| Ruff, format, `mypy --strict`, by me | passed, 59 files |
| Recorded Milan, Rome, Windsor and Toledo answers against [the run report](12-live-run-2.md) | identical |
| Tests for the new text, by me, with a temporary database | 25 passed |
| Five faults put in on purpose | all caught, see below |
| Full backend and frontend suites | run by Codex (416 and 449 passed) and by CI. Not rerun by me |
| Signed-in Playwright | not run locally. The `e2e` job covers it on the final head |

| Fault | Failing tests |
| --- | ---: |
| Airfare and road texts swapped | 12 |
| The AI's own items kept | 8 |
| The AI's explanation kept on road trips | 6 |
| Wrong label at $0 | 8 |
| Leaked sentence put back | 1 |

The tests cannot show what the real AI writes in the other rows and the assumptions. The live run after merging checks that.

Codex reports that an early local test run may have pinged the local copy's Redis port. A ping changes nothing, and no container was altered.

## Merge gate
| # | Item | Holds |
| --- | --- | --- |
| 1 | Approved scope: spec v2, #183 | yes |
| 2, 3 | Independent Claude review and QA on the reviewed SHA | yes, with `e2e` on the final head |
| 4 | Design: text only, no layout change. Widths and axe checked by Codex and `e2e` | yes |
| 5 | Codex cross-check: Claude wrote no code | n/a |
| 6 | Required checks green on the head, up to date | to confirm at merge |
| 7 | No open finding or thread | yes |
| 8 | Hard boundary untouched. The approved live run is separate | yes |
| 9 | `Refs` only | yes |

After the reviewed commit, only this file and this task's INDEX row change.
