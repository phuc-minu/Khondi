# T0023 · Clerk sign-in, `/login`, `/home` and the `/` redirect · Spec

| Field | Value |
| --- | --- |
| Task | T0023-clerk-sign-in |
| Step | 1 · Spec (under approved ADR-0002 v2) |
| Author | Claude (architect) |
| For | Codex (implementation) |
| Date (UTC) | 2026-12-01 |
| Spec version | v1 |
| Related | #93, epic #94; [ADR-0002 v2](../../architecture/ADR-0002-signed-in-ai-budgeting.md) sections 1, 2, 7, 8 and 10; owner decisions on #95 (O1 progress, O2, P4) |

## Goal
Signed-out visitors to `/` reach a Clerk sign-in page at `/login`; signed-in visitors reach Home at `/home`, which carries today's landing page. Public pages keep working with no Clerk code, and the site's footer tells the truth about cookies.

## Context and approvals
- ADR-0002 v2 was approved by the Product Owner's merge of #100 (`d4c312b`).
- 2026-12-01, recorded on #95 from the owner's instructions in the working session: the Clerk application is `app_3MsLemSo5cyrNi03uUNJNtnH1t2` (development instance); sign-in methods are **email (one-time code, no password), Google, Microsoft and GitHub** (O2); the footer becomes **"Khondi uses cookies only to keep you signed in. No analytics."** (P4); and the owner said "go ahead" to this task.
- The sign-in methods are switched on in the Clerk dashboard, not in code. Production OAuth apps for the social providers are a later owner action and out of scope.

## Scope
**In scope**

1. **Dependencies (Q12):** `@clerk/nextjs` (runtime) and `@clerk/testing` (dev, for Playwright), exact versions at least two weeks old, pinned in `package-lock.json`, each justified in the handoff with licence and alternatives.
2. **Secret hygiene first** (first commit): add `.env.*` (keeping `.env.example` tracked via `!.env.example`) and `.clerk/` to the root `.gitignore`, so a `clerk env pull` or claim file can never be committed.
3. **Runtime configuration, no build-time key.** The web build and Docker image must not need any Clerk key, so the `images` and `stack` CI jobs keep building from `.env.example`. Read `CLERK_PUBLISHABLE_KEY` and `CLERK_SECRET_KEY` at request time on the server and pass them explicitly to `clerkMiddleware(..., { publishableKey, secretKey })` and to `ClerkProvider publishableKey=...` in a dynamic (`force-dynamic`) account layout. Do not use `NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY`, because Next inlines it at build time. Confirm the pinned SDK supports this. When either key is missing, the account routes fail closed: `/`, `/login` and `/home` answer 503 with a short "Sign-in is not configured" page in the site shell, and public pages are unaffected. Add both names to `.env.example` (empty) and pass them through `compose.yaml` to the `web` service.
4. **Middleware** (`frontend/src/middleware.ts`, Next 15): `clerkMiddleware` with a `matcher` of exactly `/`, `/login` and its sub-paths, and `/home`. Nothing else runs Clerk code. ADR section 1 also lists `/budget` and `/api/budget`; T0024 adds them to the matcher when those routes exist (Q5).
   - `/`: signed in → redirect `/home`; signed out → redirect `/login`. It renders nothing.
   - `/home`: signed out → redirect `/login?redirect_url=%2Fhome`.
   - `/login`: signed in → redirect to the validated `redirect_url` (below) or `/home`.
5. **Safe redirect** (`frontend/src/lib/redirect.ts`): `safeRedirect(value: string | null): "/home"` returns the value only when it is exactly one of an allow-list (today only `/home`; T0024 adds `/budget`), otherwise `/home`. It rejects absolute URLs, `//host`, backslashes, encoded slashes and dots, whitespace and unknown paths. `/login` passes the result as the Clerk component's forced redirect, so Clerk never follows an unvalidated URL.
6. **Routes** (route group `frontend/src/app/(account)/` with its own layout holding `ClerkProvider`; the root layout gets no Clerk code):
   - `/login/[[...login]]`: Clerk `<SignIn>` with path routing at `/login`, combined sign-in and sign-up in the same flow (one page, so a first-time visitor using email or a social provider can create an account), inside the site shell, responsive and keyboard usable. A cancelled or failed sign-in leaves a usable page.
   - `/home`: today's landing page content and CTAs, moved unchanged from `frontend/src/app/page.tsx` (same headings, copy, links and `#how-it-works` anchor), plus a "Sign out" control that ends the Clerk session and returns to `/login`.
   - Delete the old `frontend/src/app/page.tsx` landing render; `/` is handled by the middleware.
7. **Navigation:** the header brand link and "Home" go to `/home`. "How it works" goes to `/about#how-it-works` (add `id="how-it-works"` to About's existing "How it works" section), so signed-out visitors can still reach it without signing in. Footer links follow the same list. "Start planning" stays `/plan`. `aria-current` keeps working on `/home`.
8. **Footer (P4):** replace the sentence with "Khondi uses cookies only to keep you signed in. No analytics." on every page.
9. **CI:** in `.github/workflows/quality.yml`, the `e2e` job only gets `CLERK_PUBLISHABLE_KEY` and `CLERK_SECRET_KEY` from GitHub Actions secrets. This adds configuration and loosens no gate (Q16). No other job changes.
10. **Tests:**
    - Vitest: `safeRedirect` for every rejected form and the allowed value.
    - Playwright without signing in: `/` → `/login`; `/home` → `/login?redirect_url=%2Fhome`; `/login` renders the Clerk sign-in; `/about`, `/plan` and `/trips/new-orleans-example` make no request to any Clerk domain and set no cookie; new footer sentence on every page; the link crawl and the banned-word scan cover `/home` (signed in) and the public pages.
    - Playwright signed in, using `@clerk/testing` (`clerkSetup`, testing token) with a Clerk test user `khondi-e2e+clerk_test@example.com` (verification code `424242`, test mode on the development instance), created in global setup through the Backend API if missing: email-code sign-in lands on `/home`; signed-in `/` and `/login` → `/home`; `/login?redirect_url=https://evil.example` and `//evil.example` land on `/home`; sign-out → `/login`, after which `/home` redirects to `/login` again; Home keeps its headings, CTAs and nav; keyboard-only sign-out; no overflow at 320px; axe clean on `/login` and `/home`.
    - Update the existing specs that assume the landing page lives at `/` so they exercise `/home` signed in. Do not weaken any assertion (Q9).
    - With the keys absent, the signed-in suite must fail with a clear message, not skip. With the keys present (CI), it runs.
11. Local runs: Codex never reads or copies any `.env` file and never sees real keys. Run unit tests, build, lint and the signed-out Playwright cases locally. The signed-in cases run in CI with the secrets. Say so in the handoff.

**Out of scope:** `/budget`, `/api/budget` and any call to the estimate API (T0024); backend changes (`CLERK_JWT_KEY` and `CLERK_AUTHORIZED_PARTIES` already exist from T0022); production instance, custom domain or social OAuth apps; Organizations; deployment.

## Acceptance criteria
1. No file matching `.env.*` (except `.env.example`) or `.clerk/` can be added to git.
2. `npm run build` and the Docker web image build succeed with no Clerk key set; with no keys at runtime, the account routes answer 503 and public pages are unchanged.
3. Signed out: `/` → `/login`; `/home` → `/login?redirect_url=%2Fhome`; `/login` shows Clerk sign-in with email, Google, Microsoft and GitHub (as enabled in the dashboard).
4. Signed in: `/` and `/login` → `/home`; email-code sign-in lands on `/home`; sign-out returns to `/login`; Home shows the former landing page unchanged.
5. Unsafe `redirect_url` values always land on `/home` (unit and browser tests).
6. Public pages load no Clerk script, make no Clerk request and set no cookie for a signed-out visitor.
7. Every page shows the new footer sentence; nav links reach `/home`, `/trips/new-orleans-example`, `/about#how-it-works` and `/about`.
8. Axe clean, keyboard usable and no horizontal overflow at 320, 375, 768 and 1280px on `/login` and `/home`. If Clerk's own component reports an axe violation that the app cannot fix, list it in the handoff with evidence; Claude decides.
9. Typecheck, lint, Vitest, build, and Playwright on both projects pass, with real output in the handoff (Q10). CI `e2e` runs the signed-in cases with the secrets.

## Dependencies
`@clerk/nextjs`, `@clerk/testing`. GitHub Actions secrets `CLERK_PUBLISHABLE_KEY` and `CLERK_SECRET_KEY` (owner action) before the PR's `e2e` job can pass.

## Risks and open questions
- If the pinned `@clerk/nextjs` cannot take its keys at runtime (Scope 3), stop and report in the handoff rather than requiring a build-time key; Claude will revise the CI plan with the owner.
- Size: likely over 400 lines with tests. If non-test code exceeds 400 lines, say so; splitting the navigation and footer changes into a second PR is acceptable.

## Approval
Covered by ADR-0002 v2 (owner merge of #100) and the owner's 2026-12-01 decisions and "go ahead" recorded on #95. Codex records this in `02-approval.md`.
