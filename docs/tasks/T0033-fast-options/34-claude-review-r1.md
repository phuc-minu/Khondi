# T0033 · Five usable destinations in under five seconds · Speed fix · Claude review and QA · round 1

| Field | Value |
| --- | --- |
| Task | T0033-fast-options |
| Step | 34 · Code review and QA, round 1 |
| Author | Claude (code reviewer and senior QA) |
| For | The merging Claude |
| Date (UTC) | 2026-12-25 16:11 |
| PR | #145 |
| Commit reviewed | `2c8715652e7b45a5791f0244802ae2b54e19e287` |
| Responds to | `33-codex-handoff.md` |
| Verdict | `APPROVE_FOR_MERGE` |

## Summary
The change matches [spec v3](31-spec-v3.md) and adds nothing else. The production diff is one file. Whether it meets the speed target is not known until the live run after merge.

## Findings
None.

## Code review checklist
- [x] Matches spec v3: deadline 4.7 s, retry minimum 2.0 s, compact `options` of `place`, `usd`, `why`, prompt `anywhere-list-v2` (Q1)
- [x] Small, focused diff: 54 lines added and 11 removed in `anywhere_provider.py`, plus tests and records (Q2, Q3)
- [x] No stubs, dead code or speculative options (Q4, Q5)
- [x] The parse step catches `ValueError`, which includes Pydantic's `ValidationError`, and returns `invalid_output` with the reported usage (Q6)
- [x] The provider answer passes a strict schema and then the existing `AnywhereList` checks before it is priced or signed (Q7)
- [x] Fully typed, no suppressions (Q8)
- [x] Tests fail without the change, see QA (Q9)
- [x] The handoff has real output and discloses its one local failure, a readiness test on fixed ports (Q10)
- [x] Existing helpers reused, no new dependency, no new logging, no secrets, no gate loosened (Q11 to Q16)
- [x] The budget-independence and data-only wording is unchanged. One category order feeds the prompt, the schema and the conversion, so they cannot drift apart

## QA results
Run on a clean export of the commit above, with throwaway PostgreSQL and Redis containers.

| Suite | Command | Status | Evidence |
| --- | --- | --- | --- |
| Backend lint, format, types | `ruff check .`, `ruff format --check .`, `mypy --strict .` | PASS | `All checks passed!`, `59 files already formatted`, `no issues found in 59 source files` |
| Anywhere unit and integration | `pytest tests/test_anywhere.py tests/test_anywhere_api.py` | PASS | `36 passed, 11 warnings in 31.57s` |
| Full backend, frontend, Playwright, stack | CI on the PR | See merge gate | Verified by the merging Claude on the final head |
| Live speed and prices | Spec v3 repeat run | NOT RUN (after merge) | |

Each deliberate change below was made in its own copy and run against the new tests:

| Change | Result | Caught by |
| --- | --- | --- |
| Deadline back to 4.0 s | 2 failed | 4.35 s case, ceiling test |
| Deadline to 5.0 s | 2 failed | 4.701 s case, ceiling test |
| Flights and Lodging swapped in conversion only | 2 failed | list-to-breakdown replay, usage test |
| Cents multiplier 10, not 100 | 2 failed | list-to-breakdown replay, usage test |
| Non-strict amounts | 1 failed | invalid-list test |
| No upper limit on amounts | 1 failed | schema test |

## Merge gate items
- [x] Codex wrote the code; Claude did not
- [x] Not a UI change
- [x] No hard-boundary item in the diff. The live run after merge is covered by Phil's approval of spec v3 (#143), at most $0.10
- [x] PR body uses `Refs #94` with no closing keyword

## Acceptance criteria coverage
| # | Criterion | Verified how | Result |
| --- | --- | --- | --- |
| 1 | 4.7 s deadline, full charge on timeout | Controlled-time tests and two mutations | pass |
| 2 | Amounts reach the right category | Six distinct amounts through to breakdowns, and the swap mutation | pass |
| 3 | Invalid lists rejected | Nine list defects at the adapter and the API, plus two type checks | pass |
| 4 | Token ceilings and worst cost unchanged | Ceiling test: 4,600, 1,500 and 17,020 microdollars per report | pass |
| 5 | Contracts unchanged | No API, token or web file changed; existing tests edited only for raw list replies and the prompt version, and the retry-window test now uses a controlled clock | pass, subject to CI |
| 6 | All checks pass | Local results above and CI | pass, subject to CI |
| 7 | Live run 10 of 10 | After merge | pending |

## Next step
The merging Claude completes the merge gate in `35-merge-record.md`.
