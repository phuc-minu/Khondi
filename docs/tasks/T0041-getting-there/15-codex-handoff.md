# T0041 · Getting there · Codex handoff

| Field | Value |
| --- | --- |
| Task | T0041-getting-there |
| Step | 15 · Implementation handoff |
| Author | Codex |
| For | Claude review and QA |
| Date (UTC) | 2026-12-31 17:58 |
| Branch | codex/t0041-ground-v2 |
| Commit tested | ae54808a7b864ab2ce5bc5be083de68b9061971f |
| PR | [#189](https://github.com/phuc-minu/Khondi/pull/189) (draft) |
| State | needs-claude-review |

Refs #169. [Spec v2](13-spec-v2.md) and [approval](14-approval.md).

## What changed

The API replaces only the accepted ground explanation and items beside the Basis assignment. Detail v5 keeps the original “Short summary, assumptions …, exclusions” wording. An earlier draft separated assumptions to fit the ceiling. The final parenthetical keeps “Short” governing all three and says to omit transport scope. Flights guidance specifies airfare only.

## Acceptance criteria

1. API matrix covers both list types, all four price combinations, misleading split labels, full amounts and unchanged Basis.
2. Compared the four JSON bodies in t0041-run2.json with [run 2](12-live-run-2.md) after merging main. Exact equality for Milan, Rome, Windsor and Toledo, Ohio. Tests convert the recorded cents back to provider dollars and use synthetic list context. Every row amount and total is checked.
3. Corrupting the ground item amount in each replay consumes both attempts and returns 502.
4. Refusal, logging, retry and size tests passed. The longest request uses 3,576 bytes plus 1,024 allowance. No margin remains.
5. Partial locally. The fake API and signed-in budget test now cover the new text. An isolated Chromium run of EstimateDetails with its CSS and Toledo data verified Tab, Space, Enter, focus, no horizontal overflow and axe. Signed-in Playwright not run locally because Clerk access is excluded.
6. Remote CI pending at handoff. Stack tests not run locally because the stack needs reserved ports and configuration. No dependency or migration changes.
7. Live calls not run. Claude owns the post-merge run.

## Commands and real output

Before implementation the Milan replay failed on the old explanation. Earlier host runs lacked ENVIRONMENT=ci and then hit a readiness test hardcoding localhost ports. The merged suite ran inside a disposable network with private PostgreSQL and Redis. The host readiness probe may have pinged the existing Redis port before the hardcoded URL was discovered. No existing container was managed or modified.

~~~text
$ python -m pytest --no-cov -q tests/test_anywhere_api.py -k 'second_run and Milan'
1 failed, 1 passed, 93 deselected, 11 warnings in 15.62s
$ ruff check .
All checks passed!
$ ruff format --check .
59 files already formatted
$ mypy --strict .
Success: no issues found in 59 source files
$ uv run --frozen pytest --cov --cov-fail-under=85 -q
Required test coverage of 85% reached. Total coverage: 96.41%
416 passed, 10 deselected, 30 warnings in 89.85s (0:01:29)
$ python (test_provider_list_schema_prompt_and_cost_ceiling with the measured value printed)
4600
$ npm run lint -- --max-warnings=0
✔ No ESLint warnings or errors
$ npm run typecheck
> tsc --noEmit
$ npm test
 Test Files  17 passed (17)
      Tests  449 passed (449)
$ npx playwright test --list
Total: 192 tests in 10 files
$ npx playwright test -c t41.config.ts --grep '@public' --workers=2
  6 passed (58.1s)
$ node t41.mjs
320 [ true, [] ]
390 [ true, [] ]
1280 [ true, [] ]
$ python -X utf8 scripts/check_diff_hygiene.py origin/main
Diff hygiene: no violations.
~~~

The temporary Playwright config moved the app to 34189. The temporary component harness printed width, overflow check and axe violations. Both were removed after execution.

## Quality and risks

Q1–Q16 checked. Q2 excludes the four recorded test fixtures. No new dependencies, gate changes or spec deviations. No change to models, prices or limits. Please verify signed-in behavior and CI on the final head. Other generated text may still contradict the row. No further filters were added.
