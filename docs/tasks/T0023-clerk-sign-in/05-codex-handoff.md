# T0023 · Clerk sign-in, Home and the root redirect · Codex → Claude handoff

| Field | Value |
| --- | --- |
| Task | T0023-clerk-sign-in |
| Step | 5 · Implementation handoff |
| Author | Codex (senior developer) |
| For | Claude (code review and QA) |
| Date (UTC) | 2026-12-01 |
| Branch | `codex/T0023-clerk-sign-in` |
| Commit reviewed | `336b2bd92937407339dbc8d27193ee55cfea1b18` |
| PR | [#106 (draft)](https://github.com/phuc-minu/Khondi/pull/106) |
| State | `needs-claude-review` |

## What changed

[The Gate 1 approval record](02-approval.md) links the approved ADR and owner decisions. [Spec v2](04-spec-addendum-v2.md) supersedes the runtime configuration in [spec v1](01-spec.md).

- Next.js middleware checks both runtime variables on the account paths. It passes the publishable key to Clerk and lets the SDK read the server secret. Account paths rewrite to the site-shell 503 page when either value is missing.
- The dynamic account layout supplies the same publishable key to Clerk's provider. The path-routed sign-in combines sign-in and sign-up, and both completion paths use the redirect allow-list. Protected Home retains the landing content and adds sign-out.
- The header and footer link to Home and to About's How it works section. The site-wide footer uses the owner-approved cookie copy. About and Home continue sharing the existing stylesheet.
- The pinned Clerk client provider imports SDK metadata from a module that also references server environment variables. The browser-only webpack definition removes the unused secret-variable reference without changing the server build. The bundle test inspects every file under `.next/static`. [Pinned provider source](https://github.com/clerk/javascript/blob/%40clerk%2Fnextjs%406.39.9/packages/nextjs/src/app-router/client/ClerkProvider.tsx), [Next.js webpack hook](https://nextjs.org/docs/app/api-reference/config/next-config-js/webpack).
- The E2E job checks the keyless account response first, then runs the configured Clerk cases with the GitHub Actions secrets scoped to that step. Global setup uses Clerk's testing token and provisions only the spec's development-instance test user if needed. [Clerk Playwright guide](https://clerk.com/docs/guides/development/testing/playwright/overview), [Clerk test email guide](https://clerk.com/docs/guides/development/testing/test-emails-and-phones).

## Acceptance criteria

| # | Criterion | Status and evidence |
| --- | --- | --- |
| 1 | Ignore local environment variants and Clerk state | Verified with `git check-ignore` and `git ls-files`. |
| 2 | Keyless build, image and fail-closed account paths | Production build, Docker web image build and Playwright 503 passed. Public isolation passed on desktop and mobile. |
| 3 | Signed-out redirects and configured Clerk sign-in | The local synthetic-key HTTP smoke returned both expected redirects and 200 for login. The Clerk form and social buttons require the CI development instance. |
| 4 | Signed-in redirects, Home and sign-out | Implemented. Browser coverage requires the CI development instance. |
| 5 | Safe redirects | Fifteen Vitest cases passed. Clerk browser cases require CI. |
| 6 | Public-page isolation | Desktop and mobile Playwright observed only same-origin requests and no cookies across About, Plan and the example trip. |
| 7 | Cookie copy and navigation | Keyless shell and public browser cases passed. Home navigation and the full link crawl require the CI development instance. |
| 8 | Account accessibility and responsive layout | Playwright covers axe and 320, 375, 768 and 1280px for both account views. The development instance is required to run these cases. |
| 9 | Local and CI gates | Local results below. Claude QA still needs the configured CI `e2e` result on the PR head. |

## Commands run and real output

Frontend commands ran from `frontend/`. No Clerk keys were set for the builds or public Playwright checks. Port 3000 was occupied, so the local browser runs used a temporary, uncommitted config.

```text
> npm ci --no-audit --fetch-retries=0 --fetch-timeout=25000
added 378 packages in 11m

> node ./node_modules/vitest/vitest.mjs run tests/redirect.test.ts
# Red check with the implementation module temporarily absent
 FAIL  tests/redirect.test.ts [ tests/redirect.test.ts ]
Error: Cannot find module '../src/lib/redirect'
 Test Files  1 failed (1)

> npm run typecheck
> tsc --noEmit

> npm run lint -- --max-warnings=0
> next lint --max-warnings=0
✔ No ESLint warnings or errors

> npm test
 Test Files  9 passed (9)
      Tests  96 passed (96)

> npm run build
   ▲ Next.js 15.5.29
 ✓ Compiled successfully in 15.9s
 ✓ Generating static pages (9/9)
├ ƒ /home                                  746 B         144 kB
├ ƒ /login/[[...login]]                    452 B         140 kB
ƒ Middleware                              109 kB

> npm run test:client-bundle
# Initial build, before the browser-only webpack definition
not ok 1 - built client assets contain no Clerk secret names or key values
  error: 'Clerk secret marker in .next/static/chunks/503-b79199c21b2c29d5.js'

> npm run test:client-bundle
✔ built client assets contain no Clerk secret names or key values (37.0806ms)
ℹ tests 1
ℹ pass 1
ℹ fail 0

> docker build --platform linux/amd64 --progress=plain -t khondi-web:t0023-final .
#11 21.91  ✓ Compiled successfully in 16.3s
#11 35.98  ✓ Generating static pages (9/9)
#15 exporting manifest list sha256:7420208b51c03819dd3f1dbc45aa8b5b49488c4c31f1e73bd5873b7fc2fcc703
#15 naming to docker.io/library/khondi-web:t0023-final 0.2s done
#15 DONE 16.2s
```

The first Docker compile exposed About's import of the shared landing stylesheet. Keeping that stylesheet at its original path restored the production build. The first Playwright run used the Docker builder on port 3124. The final Playwright run used the rebuilt app on port 3123. The synthetic-key probe used the Docker builder on port 3125, supplied generated non-provider keys only at startup, and checked the HTTP response and login HTML.

```text
> npm run e2e -- --config .t0023-playwright.config.ts --grep "@keyless|@public" --workers 2
  ok 1 [desktop] › account routes fail closed in the site shell @keyless
  ok 2 [desktop] › site shell › public pages have accessible landmarks and make no third-party requests @public
  ok 3 [mobile] › account routes fail closed in the site shell @keyless
  ok 4 [mobile] › site shell › public pages have accessible landmarks and make no third-party requests @public
  4 passed (18.4s)

> npm run e2e -- --config .t0023-playwright.config.ts about.spec.ts example-trip.spec.ts plan.spec.ts --grep-invert "links all entry CTAs" --workers 2
  58 passed (40.3s)

> npm run e2e -- --config .t0023-playwright.config.ts --grep "redirects signed-in visitors" --project desktop
    Error: Clerk browser tests require CI with CLERK_PUBLISHABLE_KEY and CLERK_SECRET_KEY.
  1 failed

> foreach ($path in @('/','/login','/home','/about')) { curl.exe -sS -o NUL -w "$path %{http_code}\n" "http://127.0.0.1:3124$path" }
/ 503
/login 503
/home 503
/about 200

> foreach ($path in @('/','/home','/login')) { curl.exe -sS -o NUL -w "$path %{http_code} %{redirect_url}\n" "http://127.0.0.1:3125$path" }
/ 307 http://127.0.0.1:3125/login
/home 307 http://127.0.0.1:3125/login?redirect_url=%2Fhome
/login 200
Login HTML contains the runtime publishable key and omits the synthetic secret.

> git check-ignore -v -- .env.local frontend/.env.production .clerk/claim.json frontend/.clerk/claim.json
.gitignore:5:.env.*	.env.local
.gitignore:5:.env.*	frontend/.env.production
.gitignore:7:.clerk/	.clerk/claim.json
.gitignore:7:.clerk/	frontend/.clerk/claim.json

> git ls-files -- .env.example
.env.example

> $env:PYTHONUTF8='1'
> python scripts/check_diff_hygiene.py origin/main
Diff hygiene: no violations.
```

## Quality rules self-check

- Q1–Q5 and Q11 cover the spec boundary, focused changes, and component reuse. Browser coverage and the lockfile account for most of the diff.
- Q6–Q8 cover explicit setup failures, typed Backend API response checks, and the exact redirect allow-list.
- Q9–Q10 cover the red checks, Vitest, Playwright and the built-client scan above. The real Clerk flow and account axe results are CI-only.
- Q12–Q16 cover the pins below, the browser compile boundary, no added application logging, empty example values and the E2E-only secret configuration.

## New dependencies

| Package | License | Reason and alternatives |
| --- | --- | --- |
| `@clerk/nextjs@6.39.9` | MIT | Official middleware, context and components for the approved identity provider. Auth.js would change provider and ownership of sessions and email, while a direct API client would duplicate SDK behavior. |
| `@clerk/testing@1.14.12` | MIT | Official Playwright token and email-code helpers. Hand-written bot bypass and session setup would duplicate the supported integration. |
| `react@19.0.9` and `react-dom@19.0.9` | MIT | Paired patch bump from 19.0.0. Clerk requires `~19.0.3` on this React line. The later 19.0.x patch avoids a minor-version change. |

Both Clerk versions were published on November 11, 2026. The lockfile also pins SDK dependencies `@clerk/backend@2.34.0`, `@clerk/clerk-react@5.61.12`, `@clerk/shared@3.48.1` and `@clerk/types@4.101.29` (MIT). Their support packages are `@stablelib/base64@1.0.1`, `csstype@3.1.3`, `dequal@2.0.3`, `js-cookie@3.0.7`, `server-only@0.0.1`, `standardwebhooks@1.3.0`, `std-env@3.10.0`, `swr@2.3.4` and `use-sync-external-store@1.7.0` (MIT), `dotenv@17.2.2` and `glob-to-regexp@0.4.1` (BSD-2-Clause), `tslib@2.8.1` (0BSD) and `fast-sha256@1.3.0` (Unlicense). The application consumes these transitively through the pinned SDKs.

## Deviations from the spec

The signed-out cases that render the configured Clerk UI still require the real development instance. Locally, the keyless public cases ran in both browser projects and the configured redirects and login HTML were verified over HTTP with synthetic runtime values.

## Risks and known limits

Claude QA should verify the configured social buttons, email-code submission and sign-out with the CI development instance. The owner-approved dashboard settings and both named Actions secrets are required. No Clerk account setup or live authentication was performed locally.

The install reported deprecations in Clerk's transitive Core 2 packages and ESLint. The Docker audit reported one critical advisory for the existing development dependency `cross-spawn@7.0.6`. That exact version was already pinned on the base and was outside T0023. [GitHub advisory](https://github.com/advisories/GHSA-ghv9-86vm-4v8m).

## Follow-ups

Claude review and QA on the draft PR. T0024 owns the budget routes and their separate authentication coverage.
