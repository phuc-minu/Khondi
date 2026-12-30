# T0038 · Country search polish · Codex → Claude handoff

| Field | Value |
| --- | --- |
| Task | T0038-country-polish |
| Step | 3 · Implementation handoff |
| Author | Codex (senior developer) |
| For | Claude (code review and QA) |
| Date (UTC) | 2026-12-30 21:38 |
| Branch | codex/T0038-country-polish |
| Commit reviewed | [224995aea15a07c0dda13707338955f2111d356b](https://github.com/phuc-minu/Khondi/commit/224995aea15a07c0dda13707338955f2111d356b) |
| PR | [#160](https://github.com/phuc-minu/Khondi/pull/160) (draft) |
| State | needs-claude-review |

## What changed
- countries.ts maps seven aliases and builds question titles from the five ambiguous names. Typo matching still uses full names.
- BudgetPlanner.tsx and its CSS module apply the existing row margin to the question section only.
- countries.test.ts checks matching, direct choices and collisions. anywhere.spec.ts and budget-api-stub.mjs exercise the form with fixture results.

## Acceptance criteria
| # | Criterion | Done? | Where |
| --- | --- | --- | --- |
| 1 | Aliases and questions | yes | Country unit cases and normalized variants |
| 2 | No request until resubmit, preserve fields | partial | Playwright checks request counts and payloads, execution pending |
| 3 | Direct choices | yes | Unit tests cover country and single-estimate paths |
| 4 | Existing destinations and typos | partial | Unit regressions passed, blank browser flow pending |
| 5 | Unique normalized names | yes | Country and question key checks |
| 6 | Full error name and fallback | partial | Browser cases added, execution pending |
| 7 | Row spacing and overflow | partial | Georgia and Trinidad at 320, 390 and 1280 px await browser verification |
| 8 | Keyboard, focus and axe | partial | Browser assertions await execution |
| 9 | Local checks and CI | partial | Remote checks and coverage pending |

## Commands run and real output
Frontend commands ran from frontend. The first run preceded implementation.

~~~text
$ npm test -- tests/countries.test.ts
 Test Files  1 failed (1)
      Tests  9 failed | 254 passed (263)

$ npm run lint -- --max-warnings=0
✔ No ESLint warnings or errors

$ npm run typecheck
> typecheck
> tsc --noEmit

$ npm test
 Test Files  16 passed (16)
      Tests  429 passed (429)

$ npm run e2e -- --list --grep '@country'
Total: 20 tests in 1 file

$ $env:ESTIMATE_PROVIDER='anthropic'
$ npm run e2e -- --list --grep '@fallback'
Total: 2 tests in 1 file

$ cd ..
$ python -X utf8 scripts/check_diff_hygiene.py origin/main
Diff hygiene: no violations.
~~~

## Quality rules self-check
Checked Q1–Q16. No exceptions.

## New dependencies
None.

## Deviations from the spec
None.

## Risks and known limits
Signed-in Playwright was not run locally because the CI Clerk development keys are absent. Discovery only is shown above. Run @country with the default provider and @fallback separately with ESTIMATE_PROVIDER=anthropic using the Playwright fake API. No live provider calls. Backend coverage and full CI were not run locally and remain for CI.

## Follow-ups (not in this PR)
None.
