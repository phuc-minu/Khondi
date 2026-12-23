# T0028 · Clerk Core 3 SDK upgrade · Spec

| Field | Value |
| --- | --- |
| Task | T0028-clerk-core3-upgrade |
| Step | 1 · Spec (Gate 1 proposal, under ADR-0002 v2) |
| Author | Claude (architect) |
| For | Phil (approval), then Codex (implementation) |
| Date (UTC) | 2026-12-23 |
| Spec version | v1 |
| Related | epic #94, #96 (T0026, blocked by this); T0023 (Clerk sign-in), T0024 (`/budget`); [ADR-0002 v2](../../architecture/ADR-0002-signed-in-ai-budgeting.md) |

## Problem
Signing in on the local stack fails. Clerk's sign-in page shows: "This app uses an outdated version of Clerk, so signing in isn't available right now" (reference `ClFxFEkS`). Khondi pins `@clerk/nextjs@6.39.9`, a Core 2 release, and Clerk now refuses Core 2 SDKs. The current release is `@clerk/nextjs@7.15.3` (Core 3). CI did not catch this, because CI signs in through `@clerk/testing` tokens, not through Clerk's hosted sign-in page.

## Goal
Move Khondi to the current Clerk SDK (Core 3) so real sign-in works again, with no change to what the product does or to the security rules in ADR-0002 v2.

## Scope
**In scope**

1. **Dependencies (Q12):** `@clerk/nextjs` to the current stable version (7.15.3 at the time of writing) and `@clerk/testing` to the current stable version (2.3.22), both pinned exactly in `frontend/package.json` and `package-lock.json`. If a release is less than two weeks old, Codex says so in the handoff and picks the newest release that is older. Licence and reason go in the handoff. Remove the React patch pin only if the new peer range allows it; otherwise keep it.
2. **Follow Clerk's Core 3 upgrade guide** (https://clerk.com/docs/guides/development/upgrading/upgrade-guides/core-3). Codex lists every breaking change that touches Khondi's Clerk code and how each was handled: `src/middleware.ts`, `(account)/layout.tsx`, `(account)/login`, `(account)/home`, `budget/page.tsx`, `api/budget/route.ts`, and `e2e/clerk.setup.ts` and `e2e/clerk-fixtures.ts`.
3. **The undocumented client option in `budget/page.tsx`:** `__unstable_invokeMiddlewareOnAuthStateChange: false` and its comment name Clerk 6.39.9. Codex checks whether Core 3 still needs, supports or documents an equivalent. The behaviour to keep is unchanged: the open budget form is not refreshed away when the session ends. If the option is gone, use the documented replacement; if there is none, Codex stops and asks (Q9) instead of inventing one.
4. **Runtime keys (T0023 addendum v2):** the middleware and providers must keep taking the publishable and secret keys from runtime environment variables, not from build-time inlining. Verify this still holds, because Core 3 changed key handling.
5. **Client bundle:** `npm run test:client-bundle` must keep passing, so no server secret reaches the browser bundle.
6. **Backend:** none expected. The backend verifies the session token with `CLERK_JWT_KEY` and `CLERK_AUTHORIZED_PARTIES`. Codex confirms, with a test or a documented check, that a token minted by the Core 3 SDK still passes the backend's checks (RS256, authorized party, expiry). If anything fails, stop and report before changing backend auth code.
7. **Tests:** existing unit and Playwright suites pass on the new SDK, desktop and mobile. Add one regression check that fails if `@clerk/nextjs` falls behind the current major again, for example a unit test that reads the pinned version and compares it with the minimum major recorded in the repo. It must not call the network.
8. **Docs:** update every place that names the old versions (`docs/tasks/T0023`, `T0024` stay as history; any live doc such as setup notes names the new version). Add the "how to know the SDK is too old" symptom to `docs/infra/local-setup.md`.

**Out of scope:** changing sign-in methods, adding sessions or roles, changing which routes are protected, the Clerk dashboard settings, T0026's end-to-end live check, any backend auth change, any other dependency upgrade except what Clerk's peer ranges force (named in the handoff).

## Acceptance criteria
1. `@clerk/nextjs` and `@clerk/testing` are on the current stable versions, pinned exactly.
2. Clerk's hosted sign-in no longer shows the "outdated version" message on the local stack. This is verified by the Product Owner (see Owner actions); CI cannot see it.
3. Protected routes behave exactly as before: `/` redirects by sign-in state, `/home`, `/budget` and `/api/budget` require a session, `/login` does not (criterion 4), and every other route still renders without any Clerk call.
4. `/login` (and `/login/verify` and other `/login/*` steps) is reachable with no session: it returns 200 and renders the sign-in form for a signed-out visitor, never a redirect to itself or an error, and it stays unreachable only for signed-in visitors, who are sent to the safe `redirect_url`. A Playwright test with no session cookie asserts this, on the new SDK, on desktop and mobile, with Clerk keys set and with them unset (the keyless page is unchanged).
5. The budget form is not wiped when the session ends (the T0024 behaviour).
6. The backend accepts a Core 3 session token and rejects expired, wrong-audience and wrong-party tokens as before.
7. `npm run lint`, `typecheck`, `test`, `test:client-bundle`, `e2e` (desktop and mobile), and all CI jobs pass, with real output in the handoff (Q10).
8. No secret or token appears in logs, screenshots, reports or the PR.

## Owner actions (hard boundary; not done by agents)
1. After the PR merges, with your real Clerk account on the local stack (`docker compose up --wait --build`, then http://localhost:3000/login), sign in once, open `/budget`, and sign out. Reply with what you saw.
2. If sign-in is still refused, share only the page's message and its reference code. Do not share keys.
3. Clerk dashboard changes, if Core 3 needs any, are yours to make. Codex lists them in the handoff and does not touch the dashboard.

## Size
Expected: a lockfile change plus roughly 20–80 lines of source and test changes. One PR. Codex says so if it is larger.

## Approval request
Phil, please merge this spec PR to approve **T0028 spec v1**. Codex will not start before it is merged. This task changes authentication code, so it stays in the owner-approval class even though the change is a dependency upgrade.
