# T0041 · Getting there · Claude review and QA, round 2

| Field | Value |
| --- | --- |
| Task | T0041-getting-there |
| Step | 5 · Code review and QA |
| Author | Claude (wrote the spec, none of this code) |
| For | Claude merge gate |
| Date (UTC) | 2026-12-31 |
| PR | #177 |
| Reviewed head SHA | 7ddd762391574bfe95d69b07fa69c2fa8377f92d |
| Verdict | APPROVE_FOR_MERGE, once every required check is green on the final head |

## Code review
Round 1 on `423a597` was posted as a [PR comment](https://github.com/phuc-minu/Khondi/pull/177#issuecomment-8258104313).

| ID | Blocking | Finding | Outcome |
| --- | --- | --- | --- |
| R1 | yes | The new prompt weakened the shared rule that treats traveller text as data, never as instructions | Fixed in [04](04-codex-rework-r1.md). A test now asserts it |
| N1 | no | Confusing `category` import | Fixed |
| N2 | no | Only one sentence is refused. "Detroit, Michigan" is not matched when the traveller typed "Detroit" | Within the spec. The live run looks for other wordings |
| N3 | no | The breakdown prompt was shortened throughout to fit the size limit, so the AI may follow it differently | The live run checks this |
| N4 | no | Names full of escaped characters are still refused as too large, as before this change | #176 |

The Basis table, refusal, retry path and logging match the spec. Logs hold a reason code and a count only.

## QA on the reviewed SHA
Run in throwaway containers with PostgreSQL 16, Redis 7.4 and fake providers.

| Check | Result |
| --- | --- |
| Backend tests | 398 passed (87 + 47 + 264) |
| Fault 1: refusal check removed | caught, 12 tests failed |
| Fault 2: Basis ignores airfare | caught, 4 failed |
| Fault 3: short place names not matched | caught, 6 failed |
| Fault 4: refuses even when both transport amounts are $0 | caught, 4 failed |
| Fault 5: weakened data-only rule | caught, 1 failed |

The signed-in browser tests run only in CI. They cover the longer text at 320, 390 and 1280 px, keyboard use, axe, and a failed breakdown.

## Design check
Text only, no new style. Checked from code and the layout tests. I did not look at screenshots. The live run includes a visual check.

## Acceptance criteria
1–6 pass. 7 and 8 depend on CI for the final head. 9 is the live run after merge.
