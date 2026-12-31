# T0040 · Believable list prices · Claude review and QA, round 1

| Field | Value |
| --- | --- |
| Task | T0040-believable-prices |
| Step | 6 · Code review, QA and design check |
| Author | Claude (this session wrote none of this code) |
| For | Claude merge gate |
| Date (UTC) | 2026-12-30 |
| PR | #167 |
| Reviewed head SHA | 1857f85fb353829181dd1495cdb49b3f5c5bfa4a |
| Verdict | APPROVE_FOR_MERGE |

## Code review
The change matches [spec v1](01-spec.md) and adds nothing else. The first head, `6192ba9`, failed CI `e2e` on one stale test expectation. It was sent back without a review file and fixed in [04](04-codex-rework-r1.md), a test-only change that Codex [cross-checked](05-codex-cross-check-r1.md).

| ID | Blocking | Finding | Outcome |
| --- | --- | --- | --- |
| N1 | no | The origin check compares names, so "Detroit, MI", "DTW" or "New York" against "New York City, New York" are not caught by code and rely on the prompt. | Within the spec. The live run checks for origin cities |
| T0040-X1 | no | The browser test accepts a longer label. | Follow-up #168 |

## QA
Backend tests and faults ran on `6192ba9`. No backend file changed after it.

| Check | Result |
| --- | --- |
| Backend, real PostgreSQL 16 | 205 passed (77 + 128) |
| Fault 1: food minimum made exclusive | caught |
| Fault 2: detail text not replaced with Khondi's | caught |
| Fault 3: origin rule removed | caught |
| Minimums against 100 prices from two earlier live runs | none refused (lowest $27.50 lodging, $16.67 food) |
| All nine required checks on the reviewed SHA | [passed](https://github.com/phuc-minu/Khondi/actions/runs/52865892176), including the signed-in browser tests |

## Design check
One notice and one label change; no new style. Checked from code and the browser layout tests. I did not look at screenshots before the merge. The live run will include a visual check.

## Acceptance criteria
All pass except the live run, which happens after merge.
