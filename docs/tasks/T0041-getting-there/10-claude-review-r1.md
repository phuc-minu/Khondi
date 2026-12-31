# T0041 · Getting there · Fix after the live run · Claude review and QA, round 1

| Field | Value |
| --- | --- |
| Task | T0041-getting-there |
| Step | 10 · Code review and QA of the fix |
| Author | Claude (wrote the brief, none of this code) |
| For | Claude merge gate |
| Date (UTC) | 2026-12-31 16:18 |
| PR | #180 |
| Commit reviewed | `7aa9f18bfcbde64d33133fa92963e84b148c767f` |
| Responds to | [09-codex-handoff.md](09-codex-handoff.md) |
| Verdict | `APPROVE_FOR_MERGE`, once every required check is green on the final head |

## Code review
The diff does the three things in the [brief](08-fix-brief.md) and nothing else. No blocking finding.

- **Same accept and refuse rules.** The checks and the retry loop are unchanged. Refusals carry a reason instead of plain text.
- **Logs are safe.** Each record holds a fixed code and a count. Validation errors are read for location and type only, and are neither logged nor chained.
- **Instruction.** Every earlier rule is still there in shorter words, and the data-only sentence is complete. The longest valid input is 4,596 against 4,600.

| ID | Blocking | Finding | Outcome |
| --- | --- | --- | --- |
| N1 | no | If an answer breaks several rules, only the first is logged | Fine for this purpose. The brief asks for one record per refusal |
| N2 | no | The instruction was shortened throughout, so the AI may follow it differently | The second live run checks this |
| N3 | no | Only 4 bytes are free under the input ceiling | T0043 changes the list instructions, not this one. Any later breakdown wording must shorten something |

## QA on the reviewed SHA
| Check | Result |
| --- | --- |
| Ruff, format, `mypy --strict` | pass, run by me |
| Backend unit tests | 252 passed, run by me |
| Integration tests, including `round_trip_excluded` | `backend` job passed in [CI](https://github.com/phuc-minu/Khondi/actions/runs/52997316896) |
| Ten made-up bad answers through the classifier | each got the expected code |
| Fault 1: answer added to the log | caught, 2 tests failed |
| Fault 2: outages logged as refusals | caught, 2 failed |
| Fault 3: wrong code for items that do not add up | caught, 1 failed |
| Fault 4: exact-copy rule removed | caught, 1 failed |
| Unmodified control copy | 26 passed |

Browser and stack tests run only in CI and are confirmed on the final head. No paid AI call was made. No page changed, so there is no design review.

## Acceptance criteria
1–5 pass. 6 is confirmed on the final head at merge.
