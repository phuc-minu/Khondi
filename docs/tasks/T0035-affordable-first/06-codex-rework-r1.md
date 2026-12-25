# T0035 · Show affordable places first · Codex rework · round 1

| Field | Value |
| --- | --- |
| Task | T0035-affordable-first |
| Step | 06 · Rework, round 1 |
| Author | Codex (senior developer) |
| For | Claude (re-review) |
| Date (UTC) | 2026-12-25 18:34 |
| PR | [#148](https://github.com/phuc-minu/Khondi/pull/148) (draft) |
| Commit after rework | `4b45f038189fa354ade82032bd2f98e41b1ae35c` (tested before this record) |
| Responds to | [04-claude-review-r1.md](04-claude-review-r1.md), [backend finding](https://github.com/phuc-minu/Khondi/pull/148#issuecomment-8071516834) and [browser failure](https://github.com/phuc-minu/Khondi/actions/runs/51816697162/job/160194293645) |
| State | `needs-claude-review` |

## Response to each finding

| ID | Action | Commit | Notes |
| --- | --- | --- | --- |
| R1 (Q5) | Retained the shared key | `cf490e0` | The non-blocking review accepts an explicit affordability group in the key because it states the approved rule directly. |
| R2 (Q9) | Fixed the database-backed replay | `f7bd118` | Each option gets its own copy of the fixture category lines before assigning six distinct amounts. At a $3,000 budget the provider totals are $1,821, $3,621, $621, $21 and $2,421. The expected indices are `[3, 2, 0, 4, 1]`. The test opens every card and checks its destination, total and category amounts, along with the existing token, retry, attempt and spend behavior. |
| R3 (Q9) | Fixed the browser expectations | `f7bd118` | Both Anywhere and budget specs use the same expected display order. The first Tab still tests focus and now expects Montréal, Canada. The stub assigns indices before sorting and still uses the original fixture indices for detail lookups. |

## Commands run and real output

Local checks on the tested SHA used PostgreSQL 16 in `khondi-t0035-r1-postgres` on loopback port 55435. The API tests use fixtures and mock provider transports. The offline browser run used the built frontend, the project estimate stub and the T0033 Part C Clerk double on loopback ports 44380–44382. The signed-in browser cases against hosted Clerk, the full backend coverage suite and the Docker image and Compose jobs were left to hosted CI.

```text
$ pytest -q --no-cov tests/test_anywhere_api.py tests/test_estimate_api.py tests/test_anywhere.py tests/test_budget_contract.py --tb=short --disable-warnings
88 passed, 11 warnings in 103.31s (0:01:43)

$ ruff check .
All checks passed!
$ ruff format --check .
59 files already formatted
$ mypy --strict .
Success: no issues found in 59 source files

$ npm run lint -- --max-warnings=0
✔ No ESLint warnings or errors
$ npm run typecheck
> tsc --noEmit
$ npm test
Test Files  15 passed (15)
     Tests  149 passed (149)
$ npm run test:client-bundle
ℹ pass 1
ℹ fail 0
$ node node_modules/@playwright/test/cli.js test --config playwright.config.ts --workers=2 --grep '@anywhere|opens five destination ideas|overage on every card'
18 passed (30.8s)

$ python -X utf8 scripts/check_diff_hygiene.py origin/main
Diff hygiene: no violations.
```

The local production build exited 0. Windows warned that it could not copy the dependency junction into the standalone output. The browser run exercised the built Next.js app via `next start`. The local test container and temporary browser folder were removed after verification.

For the mutation check, I temporarily renumbered `option_index` after sorting and restored the source immediately after the test. The test failed when the first sorted card opened another destination's breakdown, before reaching the expected-index assertion.

```text
$ pytest -q --no-cov tests/test_anywhere_api.py::test_luna_reserves_each_of_twelve_attempts --tb=short --disable-warnings
assert breakdown["destination"] == card["destination"]
E   AssertionError: assert 'New Orleans' == 'San José, Costa Rica'
1 failed, 11 warnings in 31.68s
```

The hosted run below verified all nine required jobs on the previous PR head. The subsequent merge from `main` changed task documentation only. Hosted checks on the final PR head are separate. [Hosted run 51818339511](https://github.com/phuc-minu/Khondi/actions/runs/51818339511)

```text
$ gh run view 51818339511 -R phuc-minu/Khondi --json headSha,jobs --jq '.headSha, (.jobs[] | [.name,.conclusion] | @tsv)'
9811d7fb7846643703f0c45fce2b7c0b671ee969
repo-tooling	success
detect	success
secret-scan	success
diff-hygiene	success
backend	success
frontend	success
e2e	success
images	success
stack	success
```

## Anything else changed

Merged `origin/main` at `f53f289` and then `7a6e717`. Resolved the task index conflicts using the rows from `main` and the T0035 row from this branch. All rework source edits are in tests. The backend and browser test scans found no other remaining assertion that depended on closest-first ordering, apart from the deliberate test that rejects it.
