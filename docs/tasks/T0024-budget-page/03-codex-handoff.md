# T0024 · Signed-in budget page · Codex → Claude handoff

| Field | Value |
| --- | --- |
| Task | T0024-budget-page |
| Step | 3 · Implementation handoff |
| Author | Codex (senior developer) |
| For | Claude (code review and QA) |
| Date (UTC) | 2026-12-03 18:05 |
| Branch | `codex/T0024-budget-page` |
| Implementation commit tested | `473976a03d5f85e9c228b5a47f8f099805bddc85` |
| PR | [#107](https://github.com/phuc-minu/Khondi/pull/107) (draft) |
| State | `needs-claude-review` |

## What changed

- Middleware protects `/budget` and `/api/budget`, and the redirect allow-list accepts the exact `/home` and `/budget` paths.
- The budget route handler checks Clerk's session, reads its session token, validates the trip and proxies the request to the internal API with a 45-second deadline. It validates upstream JSON and logs the outcome and upstream status. [Clerk App Router auth reference](https://clerk.com/docs/reference/nextjs/app-router/auth)
- The planner validates dates on the Chicago calendar and shows the server-calculated USD estimate, assumptions and exclusions. It holds trip details in memory for editing and recovery.
- Home and the public demo results link to the planner. The demo link is a plain anchor and forwards no answers.
- Both stacks validate the shared JSON fixtures. Backend API tests validate actual error responses against that contract. Playwright runs against a local fixture server that requires a bearer header.

## Acceptance criteria

| # | Criterion | Status | Evidence |
| --- | --- | --- | --- |
| 1 | Budget sign-in redirect, safe return and signed-out JSON | Implemented, CI browser verification pending | Redirect and route unit tests passed. Configured Playwright covers the full login and API path. |
| 2 | Itemized estimate, total, comparison, assumptions and exclusions | Implemented, CI browser verification pending | Shared contract passed. Signed-in Playwright covers under, over and on-budget results. |
| 3 | Error states and unavailable fallback | Implemented, CI browser verification pending | Vitest covers network, timeout, invalid JSON and unexpected contracts. Signed-in Playwright covers the typed messages and actions. |
| 4 | Session expiry retains the trip and offers sign-in | Implemented, CI browser verification pending | Signed-in Playwright signs out in another tab of the same context. |
| 5 | Inline, announced validation | Implemented, CI browser verification pending | Vitest covers Chicago dates and request bounds. Signed-in Playwright covers browser and API field errors. |
| 6 | Public demo link and helper, no answers or Clerk requests | Passed locally | Public Playwright passed in desktop and mobile, including keyboard access and the cookie check. |
| 7 | Home links to Budget | Implemented, CI browser verification pending | Signed-in Playwright enters through the Home link. |
| 8 | Cross-stack contract fixtures | Passed | Vitest and pytest, including real API error responses. |
| 9 | Axe, keyboard and narrow layouts | Partial verification | Signed-out and keyless desktop/mobile passed locally. The signed-in form, validation, submitting, result and error states are covered in CI. |
| 10 | Quality gates | Partial verification | Local evidence and implementation-commit CI results are below. Signed-in Playwright runs only in CI. |

## Commands run and real output

Before implementation:

```text
$ node node_modules/vitest/vitest.mjs run tests/redirect.test.ts tests/budget-route.test.ts tests/budget-contract.test.ts
Error: Cannot find module '../src/lib/budget-estimate'
Error: Cannot find module '/src/app/api/budget/route'
AssertionError: expected '/home' to be '/budget'
 Test Files  3 failed (3)
      Tests  1 failed | 18 passed (19)
```

Frontend on Windows:

```text
$ npm ci
added 378 packages, and audited 379 packages in 14m
1 critical severity vulnerability

$ npm run typecheck
> tsc --noEmit

$ npm run lint
✔ No ESLint warnings or errors

$ npm test
 Test Files  11 passed (11)
      Tests  111 passed (111)

$ npm run build
 ✓ Compiled successfully in 12.6s
 ✓ Generating static pages (10/10)
├ ƒ /api/budget                            132 B         103 kB
├ ƒ /budget                              4.22 kB         137 kB

$ npm run test:client-bundle
✔ built client assets contain no Clerk secret names or key values (39.2771ms)
ℹ tests 1
ℹ pass 1
ℹ fail 0
```

Clerk variables were unset for the build. The lockfile was unchanged. An auxiliary Node 22.12 Linux container run of Vitest hit a loopback connection refusal in the existing telemetry test. The full Windows Vitest run and GitHub frontend check passed.

Playwright used a temporary uncommitted config against the keyless production build on port 33024 because port 3000 was occupied.

```text
$ npm run e2e -- --config=playwright.t0024.local.ts e2e/keyless.spec.ts e2e/budget.spec.ts --grep '(@keyless|public demo)' --workers=2
Running 6 tests using 2 workers
  6 passed (22.2s)

$ npm run e2e -- --config=playwright.t0024.local.ts e2e/plan.spec.ts --grep-invert 'links all entry CTAs' --workers=2
Running 12 tests using 2 workers
  12 passed (24.5s)

$ npm run e2e -- --config=playwright.t0024.local.ts e2e/budget.spec.ts --grep 'protects the page and API'
Error: Clerk browser tests require CI with CLERK_PUBLISHABLE_KEY and CLERK_SECRET_KEY.
  2 failed
```

The last command verified that both local projects stop at the Clerk configuration guard before attempting sign-in.

Backend static checks used `python -m uv` on Windows. The pytest command ran with Docker PostgreSQL and Redis and again in GitHub Actions. The first Windows pytest run used alternate ports and failed only `test_readyz_uses_ci_services`, which hardcodes the CI ports. The Linux Docker rerun used those ports in its isolated network namespace and passed all 123 selected tests. Its coverage report warned about Windows source paths from the mounted worktree. The clean GitHub run supplied the coverage result below. [GitHub backend job](https://github.com/phuc-minu/Khondi/actions/runs/47168968972/job/144476843682)

```text
$ python -m uv run ruff check .
All checks passed!
$ python -m uv run ruff format --check .
40 files already formatted
$ python -m uv run mypy --strict .
Success: no issues found in 40 source files

$ uv run pytest --cov --cov-fail-under=85
tests/test_budget_contract.py ..                                         [  9%]
Required test coverage of 85% reached. Total coverage: 95.03%
=============== 123 passed, 7 deselected, 28 warnings in 20.44s ================
```

```text
$ PYTHONUTF8=1 python scripts/check_diff_hygiene.py origin/main
Diff hygiene: no violations.
```

## Quality rules self-check

- Q1–Q5 and Q11–Q13. The change follows spec v1 and uses the existing styles, redirect helper, settings and logging. Production code totals 384 changed lines, within the single-PR threshold. The full diff includes the spec, shared fixtures, test coverage and handoff.
- Q6–Q8. Typed parsers guard requests, results and errors. Unusable upstream responses become the typed unavailable state.
- Q9–Q10. Regression failures and actual local and CI output are recorded above.
- Q14–Q16. Proxy logs record the outcome and upstream status. The quality workflow and thresholds are unchanged.
- Exceptions: none.

## New dependencies

None.

## Deviations from the spec

None. The proxy requires an application/json content type to prevent simple cross-origin form submissions. An upstream authentication configuration error uses the UI's service-unavailable message and retry action.

## Risks and known limits

The browser stub verifies that the web tier sends a bearer header. T0026 covers issuer and authorized-party compatibility with the real FastAPI verifier, including `CLERK_AUTHORIZED_PARTIES`. Claude should verify the signed-in Playwright cases and accessibility on the final PR head.

## Follow-ups

Full-stack browser verification remains T0026 (#96).
