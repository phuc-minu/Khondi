# T0028 · Clerk Core 3 SDK upgrade · Codex handoff to Claude

| Field | Value |
| --- | --- |
| Task | T0028-clerk-core3-upgrade |
| Step | 3 · Implementation handoff |
| Author | Codex |
| For | Claude (code review and QA) |
| Date (UTC) | 2026-12-23 17:08 |
| Branch | `codex/T0028-clerk-core3-upgrade` |
| Implementation commit | `543869c914d233c84f7ceabad6a9f31c66c3677c` |
| PR | [#111](https://github.com/phuc-minu/Khondi/pull/111) (draft) |
| State | `needs-claude-review` |

The frontend moves to Clerk Core 3 under [spec v1](01-spec.md) and the [recorded Gate 1 approval](02-approval.md). The budget provider uses the renamed option. The signed-out browser tests exercise `/login` and `/login/verify`, and the unit suite enforces the exact SDK pin and the Core 3 minimum. The local setup guide describes the outdated-SDK error.

## Core 3 compatibility

| Change or integration point | Handling |
| --- | --- |
| `__unstable_*` renamed to `__internal_*` | `budget/page.tsx` uses `__internal_invokeMiddlewareOnAuthStateChange: false`, the equivalent named in the migration guide. The App Router server provider omits the option from its public prop type but spreads it into its client provider, which checks it before calling `router.refresh()`. The app keeps the existing prop spread and cross-tab sign-out browser test. [Core 3 guide](https://clerk.com/docs/guides/development/upgrading/upgrade-guides/core-3#unstable-methods-renamed-to-internal) |
| Runtime `secretKey` middleware option requires `CLERK_ENCRYPTION_KEY` | `middleware.ts` continues to pass only the request-time publishable key as an option. Clerk reads the server key from the runtime `CLERK_SECRET_KEY` environment variable. The account layout and budget provider both read `CLERK_PUBLISHABLE_KEY` at request time. The app retains its missing-keys guard. CI builds before supplying either key, then starts that build in both modes. [Core 3 guide](https://clerk.com/docs/guides/development/upgrading/upgrade-guides/core-3#encryption-key-required-when-passing-secretkey-at-runtime) |
| Legacy sign-in redirects removed | The catch-all login page already sets `forceRedirectUrl` and `signUpForceRedirectUrl` with `safeRedirect`. The account layout's `afterSignOutUrl` and Home's `SignOutButton redirectUrl` remain supported. [Core 3 guide](https://clerk.com/docs/guides/development/upgrading/upgrade-guides/core-3#legacy-redirect-props-removed) |
| Next.js and React minimum versions | Next.js 15.5.29 meets the SDK peer range. React and React DOM remain at 19.0.9 because the peer range for 19.0 starts at 19.0.3. Both SDKs require Node.js 20.9 or newer. CI uses Node.js 22. |
| Signed-out server actions and client `getToken()` changes | The application checks `userId` in middleware and the budget route. It does not call `auth.protect()` or use client `getToken()`. The budget route still calls server `auth().getToken()` with no JWT template and forwards the original session token. |
| Clerk Playwright helpers | `clerkSetup({ publishableKey, secretKey, dotenv: false })`, `setupClerkTestingToken({ page })`, and `clerk.signIn` with `email_code` retain their signatures in 2.3.19. The existing setup and email-code fixture still typecheck. [Clerk Playwright helpers](https://clerk.com/docs/guides/development/testing/playwright/test-helpers) |

## Backend verification

Core 3's server `auth()` defaults to session tokens, and `getToken()` without a template returns the original Clerk session JWT. Clerk's documented v2 session contract supplies `sub`, `sid`, `azp`, `exp`, and `nbf` for a normal browser sign-in. The existing verifier accepts RS256 with the configured instance public key and validates the configured origin against `azp`. The offline smoke check exercised the current `verify_account` with those claims, an in-memory signing key, and the verifier's normal settings. It also exercised expiration, an unexpected `aud`, and a wrong `azp`. This documents compatibility with the session token contract. No live Clerk token was available in the local environment. [Clerk session tokens](https://clerk.com/docs/guides/sessions/session-tokens) · [Manual JWT verification](https://clerk.com/docs/guides/sessions/manual-jwt-verification)

## Acceptance criteria

| # | State | Evidence or remaining verification |
| --- | --- | --- |
| 1 | Done | Exact runtime and test SDK pins in the manifest and lockfile, selected by the approved release-age rule. |
| 2 | Owner check pending | Phil signs in locally after merge to verify the hosted sign-in error is gone. |
| 3 | Partial | Keyless account and API routes fail closed. Public pages passed the browser checks for no Clerk request or cookie. Configured access control and redirects are covered by existing keyed CI tests. |
| 4 | Partial | Both Playwright projects cover direct navigation without a session cookie. The keyless fallback keeps its existing 503 status and stays at the requested URL. With Clerk keys, the tests assert HTTP 200 at the requested path and a visible sign-in form. Keyed results are pending. |
| 5 | Keyed CI pending | The Core 3 option is forwarded in the installed package. The existing cross-tab sign-out test checks for 401 and retained form values. |
| 6 | Documented and verified offline | Real verifier returned 200 for the documented session claims and 401 for the three invalid cases. The owner sign-in and authenticated budget flow provide live confirmation. |
| 7 | Local checks passed | The implementation commit's backend, frontend, detect, diff-hygiene, repo-tooling and secret-scan jobs had passed when recorded. Images and keyed E2E were pending. Check the draft's current head before review. [Implementation run](https://github.com/phuc-minu/Khondi/actions/runs/51390071038) · [Current GitHub checks](https://github.com/phuc-minu/Khondi/pull/111/checks) |
| 8 | Local checks passed | The browser bundle scan passed. Local evidence contains statuses and test summaries. |

## Commands and output (Q10)

```text
> npm run test -- tests/clerk-version.test.ts   [with the original Core 2 pin]
AssertionError: expected 6 to be greater than or equal to 7
 Test Files  1 failed (1)
      Tests  1 failed (1)

> npm install --no-audit --no-fund
added 10 packages, removed 11 packages, and changed 6 packages in 11s

> npm run lint
✔ No ESLint warnings or errors

> npm run build   [ENVIRONMENT=ci and API_BASE_URL=http://api:8000, with no Clerk keys]
 ✓ Compiled successfully in 19.1s
 ✓ Generating static pages (10/10)
├ ƒ /login/[[...login]]                    388 B         150 kB
ƒ Middleware                              118 kB

> npm run typecheck
> tsc --noEmit

> npm run test
 Test Files  12 passed (12)
      Tests  112 passed (112)

> npm run test:client-bundle
✔ built client assets contain no Clerk secret names or key values (171.9785ms)
ℹ tests 1
ℹ pass 1
ℹ fail 0

> npm run e2e -- --config $localConfig --grep '@keyless|@public'
  ok 2 [mobile] › e2e\keyless.spec.ts:3:1 › account routes fail closed without a session cookie in the site shell @keyless (1.5s)
  ok 1 [desktop] › e2e\keyless.spec.ts:3:1 › account routes fail closed without a session cookie in the site shell @keyless (1.6s)
  ok 3 [desktop] › e2e\shell.spec.ts:10:3 › site shell › public pages have accessible landmarks and make no third-party requests @public (4.9s)
  ok 4 [mobile] › e2e\shell.spec.ts:10:3 › site shell › public pages have accessible landmarks and make no third-party requests @public (5.2s)
  6 passed (10.8s)

> docker run --rm -i --network none [read-only backend source mount] --entrypoint python khondi-api:latest -
documented Clerk v2 session claims: 200
expired: 401
unexpected audience: 401
wrong authorized party: 401

> python -X utf8 scripts/check_diff_hygiene.py origin/main
Diff hygiene: no violations.
```

The local Playwright command reused the keyless build and the repository config, with port 3030 in a temporary config because another process occupied port 3000. The keyed browser suite was not run locally because the required development instance credentials were absent. The Windows diff hygiene command needed `-X utf8` to decode the Git diff.

## Dependencies (Q12)

| Pin | License | Reason and alternatives |
| --- | --- | --- |
| `@clerk/nextjs@7.15.0` | MIT | Official Next.js App Router SDK for the approved provider. Core 2 is refused by hosted sign-in. A provider migration or direct API implementation would change scope. |
| `@clerk/testing@2.3.19` | MIT | Official Clerk Playwright helpers for the Core 3 stack. These preserve testing-token setup and email-code fixtures without requiring custom Clerk test plumbing. |

The npm registry published the then-current releases `7.15.3` and `2.3.22` on 2026-12-18 at 17:22 UTC. The approved age floor selects `7.15.0` and `2.3.19`, published on 2026-12-11 at 22:48 and 22:49 UTC respectively. The lockfile pins the transitive packages selected by the SDKs. All changed or added transitive releases report the MIT license in their package metadata. Clerk supplies the backend, React, Mosaic and shared packages. Their declared dependencies supply Floating UI, TanStack Query Core, `tabbable`, `js-cookie` and `standardwebhooks`. The project imports none of those transitive packages directly.

## Review and owner actions

Claude should verify the keyed desktop and mobile login, sign-out, safe redirects, and budget form retention on the draft head. The local result for login without keys follows the spec's unchanged keyless page clause and the existing 503 test. No Clerk dashboard change is required for this SDK migration with the existing instance configuration. After merge, Phil rebuilds the local stack, signs in at `/login`, opens `/budget`, and signs out. Phil reports the page message and reference code if the hosted path still refuses sign-in.
