# T0026 · Signed-in budgeting end-to-end verification · Codex handoff

| Field | Value |
| --- | --- |
| Task | T0026-signed-in-e2e |
| Step | 3 · Implementation handoff |
| Author | Codex |
| For | Claude (code review and QA) |
| Date (UTC) | 2026-12-23 |
| Branch | `codex/T0026-signed-in-e2e` |
| Implementation commit tested | `7387d861b6b423bc98c51ab916ca903d435a4060` |
| PR | [Draft PR for this branch](https://github.com/phuc-minu/Khondi/pulls?q=is%3Apr+head%3Acodex%2FT0026-signed-in-e2e) |
| State | `needs-claude-review` |

## What changed

- Playwright counts estimate requests received by its loopback stub, including requests the stub rejects. The missing, malformed and expired session checks use unique synthetic trip origins so parallel browser workers cannot affect the count.
- The Compose test sends test-signed JWTs to the running API and checks persisted usage, settled synthetic spend and provider calls correlated by trace ID. The existing `stack` job provisions its own ephemeral test signing pair and uses the fixture provider with synthetic token prices and a one-request daily limit.

## Audit of Part A, Scope 1–5

| Scope | Flow | Existing coverage on `main` | Part A coverage added |
| --- | --- | --- | --- |
| 1 | Audit before edits | Browser, backend integration and Compose tests reviewed | This table |
| 2 | Signed-out root and signed-in root and login redirects | `frontend/e2e/account.spec.ts` redirects signed-out visitors to Login and signed-in visitors to Home | Existing coverage |
| 2 | Sign-in to Home, navigation and sign-out to Login | `account.spec.ts` verifies email-code sign-in and keyboard sign-out. `navigation.spec.ts` follows Home and public links. | Existing coverage |
| 2 | Budget redirect and return after sign-in | `frontend/e2e/budget.spec.ts` covers direct entry and return to a blank form via the demo link | Added visible sign-in and zero stub calls for a valid trip sent without a session |
| 2 | Public routes without a session or estimate requests | `frontend/e2e/shell.spec.ts` opens `/about`, `/plan` and `/trips/new-orleans-example` without cookies or third-party requests. `budget.spec.ts` checks the public demo for background requests. | Shell also rejects same-origin API calls. `/privacy` returned 404 and has no route on the approved base. |
| 2 | Missing, expired or invalid session makes zero provider calls | `backend/tests/test_estimate_api.py` covers rejected JWTs with a counting provider. `budget.spec.ts` covers sign-out from a second tab and the sign-in-again link in an open form. | `budget.spec.ts` asserts zero requests at the stub for absent, malformed and naturally expired Clerk tokens and checks the budget login redirect. The successful estimate checks the same counter. |
| 3 | Successful estimate and AI label | `budget.spec.ts` checks under, on and over budget, categories, label, assumptions and edit behavior | Existing behavior assertions |
| 3 | Daily limit, in flight, paused, timeout, rate limited, unavailable, incomplete and invalid input | `budget.spec.ts` drives each typed response through the stub and checks the displayed error | Existing typed response coverage |
| 3 | Keyboard completion, result and error focus, 320 px and 390 px, axe | `budget.spec.ts` covers keyboard completion, result focus and 320 px validation, loading, results and errors | Focus assertions on client validation and server errors. The existing success flow also checks 390 px form and result layout with axe. |
| 4 | Successful fixture estimate, usage, spend and second-request daily limit | `backend/tests/test_estimate_api.py` covers the API and database in-process. `backend/tests/stack` covered health and PostgreSQL without estimates. | `backend/tests/stack/test_budget_estimates.py` covers the live Compose API, one usage increment, 950 microdollars of synthetic spend, cleared reservations and the second request's daily limit. |
| 4 | No token or wrong authorized party stops before the provider, and logs omit trip text | `backend/tests/test_estimate_api.py` covers JWT rejection and log redaction in-process | The Compose test checks the rejects, including an expired JWT, and sees exactly one provider log for the successful trace. The origin and dates are absent from API logs. |
| 5 | Existing `e2e` and `stack` jobs with fixture estimates | `e2e` already runs Playwright with the loopback stub. `stack` already collects the marked suite. | Added the signing pair and fixture settings to `stack`. Neither `CLERK_JWT_KEY` nor `CLERK_AUTHORIZED_PARTIES` needs a repository Variable. The browser job keeps its development Clerk configuration. |

## Acceptance criteria

| # | Criterion | Status |
| --- | --- | --- |
| 1 | Scope 2–4 passes in CI, with an audit of the new coverage | Partial. The current public routes are covered. `/privacy` is missing and authenticated Playwright awaits CI. |
| 2 | No valid session produces zero provider calls | Covered by the browser stub assertions, existing backend integration coverage and the new Compose trace assertions. Configured Clerk browser verification awaits CI. |
| 3 | CI uses fixture estimates and required checks pass with evidence | Partial. The workflow selects the fixture and has no model-provider credential inputs. Local evidence is below. CI and the configured Clerk Playwright/axe results are pending. |
| 4 | Claude records the paid Part B smoke and cap | Assigned to Claude after Part A. |
| 5 | Issue closure follows post-merge `e2e` and the Part B record | Pending release QA and smoke. |

## Commands run and real output

The outputs below are excerpts from the local runs.

```text
$ python -m uv run --frozen ruff check .
All checks passed!
$ python -m uv run --frozen ruff format --check .
48 files already formatted
$ python -m uv run --frozen mypy --strict .
Success: no issues found in 48 source files
$ python scripts/check_diff_hygiene.py origin/main
Diff hygiene: no violations.
```

```text
$ uv run --frozen pytest --cov --cov-fail-under=85
platform linux -- Python 3.12.16, pytest-8.3.4, pluggy-1.7.0
collected 184 items / 8 deselected / 176 selected
Required test coverage of 85% reached. Total coverage: 93.01%
=============== 176 passed, 8 deselected, 30 warnings in 30.45s ================
```

The Windows coverage run could not bind the readiness test's fixed PostgreSQL port. The full rerun used an isolated Linux container with PostgreSQL and Redis on the CI ports and the shared frontend fixtures in their repository-relative location.

```text
$ npm run build
 ✓ Compiled successfully in 22.4s
 ✓ Generating static pages (10/10)
$ npm run lint -- --max-warnings=0
✔ No ESLint warnings or errors
$ npm run typecheck
> tsc --noEmit
$ npm test
 Test Files  12 passed (12)
      Tests  112 passed (112)
$ npm run test:client-bundle
✔ built client assets contain no Clerk secret names or key values (30.7603ms)
ℹ pass 1
ℹ fail 0
```

```text
$ npm run e2e -- --grep '@keyless|@public|passes axe|no axe violations' --grep-invert 'Login fits|Home fits'
  12 passed (26.3s)
$ npm run e2e -- --workers=4 keyless.spec.ts about.spec.ts example-trip.spec.ts plan.spec.ts
    Error: Clerk browser tests require CI with CLERK_PUBLISHABLE_KEY and CLERK_SECRET_KEY.
  2 failed
    [desktop] › e2e\plan.spec.ts:172:1 › links all entry CTAs and fits the 320px viewport with a 44px header target
    [mobile] › e2e\plan.spec.ts:172:1 › links all entry CTAs and fits the 320px viewport with a 44px header target
  62 passed (40.5s)
$ Invoke-WebRequest -SkipHttpErrorCheck -MaximumRedirection 0 http://localhost:3000/privacy
GET /privacy -> 404
```

The authenticated browser assertions and signed-in axe scans did not execute locally. The two configured cases selected by the broader public-file run stopped at Clerk fixture setup. The `e2e` job runs those cases with its existing Clerk development configuration.

```text
$ docker compose up --wait --build
 Container khondi-t0026-verification-api-1 Healthy
 Container khondi-t0026-verification-web-1 Healthy
$ python -m uv run --frozen pytest -m stack --no-cov -v
collected 184 items / 176 deselected / 8 selected
tests/stack/test_budget_estimates.py::test_authenticated_fixture_accounts_for_spend_and_rejects_denied_requests PASSED [ 12%]
========== 8 passed, 176 deselected, 11 warnings in 63.73s (0:01:03) ==========
```

The local Compose run used disposable volumes and alternate bindings so the existing developer stack could stay up. Compose read the tracked example configuration and generated test settings. The workflow shows the equivalent settings for the CI stack.

## Quality rules self-check

- Q1–Q3 and Q9–Q13. The diff contains tests, their CI configuration, and task records. It reuses the browser and Compose fixtures and the existing API error contract. No new dependencies.
- Q4–Q8 and Q14–Q16. The checks exercise real routes, typed responses and the existing structured logs. The test signing material is generated per run. The job keeps the existing quality gates and fixture estimates.

## Deviations and follow-ups

- The spec lists `/privacy` as public. It returns 404 on the approved build. Claude should reconcile that acceptance item with the owner before treating it as complete. The current public routes have coverage.
- The expired-token browser test waits for a Clerk-issued test session token to expire and sends it without refresh credentials. CI must confirm the expected behavior with the existing Clerk development instance.
