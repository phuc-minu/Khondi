# T0024 · Signed-in budget page `/budget` and `/api/budget` · Spec

| Field | Value |
| --- | --- |
| Task | T0024-budget-page |
| Step | 1 · Spec (under approved ADR-0002 v2) |
| Author | Claude (architect) |
| For | Codex (implementation) |
| Date (UTC) | 2026-12-03 |
| Spec version | v1 |
| Related | #99, epic #94; [ADR-0002 v2](../../architecture/ADR-0002-signed-in-ai-budgeting.md) sections 1, 3, 4, 7 and 9; T0022 (API, merged), T0023 (sign-in, merged); product decisions P1–P3 on #94 |

## Goal
A signed-in traveler enters a New Orleans trip at `/budget` and gets an itemized AI estimate compared with their budget, with clear, accessible states for every outcome. Visitors to the public `/plan` demo can follow a link that asks them to sign in first.

## Approvals
- ADR-0002 v2, approved by the Product Owner's merge of #100.
- Product decisions recorded on #94 on 2026-12-03: **P1 accepted**, using the PM's label, disclosure and result content; **P2** New Orleans is the only destination; **P3** keep `/plan` public and add the link "Get an AI trip estimate" to `/budget`, which requires sign-in and passes no demo answers. The owner confirmed this as the Gate 1 approval for the `/plan` change.
- The Product Owner asked to start T0024 on 2026-12-03.

## Scope
**In scope**

1. **Routing and middleware** (`frontend/src/middleware.ts`, `frontend/src/lib/redirect.ts`):
   - Add `/budget` and `/api/budget` to the matcher.
   - `/budget` signed out → `/login?redirect_url=%2Fbudget`.
   - `/api/budget` signed out → `401` JSON `{"code":"unauthenticated","message":"Sign in to get an estimate."}`, never a redirect.
   - Keys missing: `/budget` gets the existing 503 "not configured" page; `/api/budget` gets `503` JSON `{"code":"auth_not_configured", ...}`.
   - Extend the redirect allow-list to exactly `/home` and `/budget`, with unit tests.
2. **Route handler** `POST /api/budget` (`frontend/src/app/api/budget/route.ts`), following the existing `api/diagnostics/echo/route.ts` patterns (`loadSettings`, `log`, timeouts, typed results):
   - Check the session first. No `userId` → 401. Then get the session token with Clerk's `auth().getToken()`.
   - Parse the body with a zod `strictObject` mirroring the API's `EstimateRequest`. Invalid → `422` `{"code":"invalid_input","fields":[...]}` without echoing values.
   - Forward to `${API_BASE_URL}/v1/budget-estimates` with `Authorization: Bearer <token>`, `content-type: application/json` and a 45-second timeout (two provider attempts of 20 seconds, plus overhead).
   - Parse the upstream answer with zod: a `BudgetEstimate` on 200, otherwise the API's error shape `{code, message, ...}` with its known codes (`unauthenticated`, `auth_not_configured`, `invalid_input`, `limit_reached`, `provider_unavailable`, `estimate_incomplete`). Pass a validated answer through with its status. A network error, timeout, non-JSON body or unknown shape → `503 {"code":"provider_unavailable","reason":"unavailable", ...}` (Q6, Q7).
   - Log one line per call with the outcome code and upstream status only. Never log the token, user ID, body or estimate.
3. **Page** `/budget` (`frontend/src/app/(account)/budget/page.tsx` plus one client component), in the site shell, reusing T0017 tokens, `LinkButton`, the `/plan` form styles and `lib/money.ts`:
   - h1 "Get an AI trip estimate".
   - Fields: "Leaving from (U.S. city or airport)" (text, 2–80 characters); a fixed, read-only line "Destination: New Orleans, Louisiana" (the request sends `"new-orleans"`); start date; end date; adults (1–8); children (0–6); "Your total budget (USD)" (whole dollars, 100–100,000).
   - Client validation mirrors the server rules: 1–14 nights; start from today to 365 days ahead, using today's date in America/Chicago. Errors are inline, linked with `aria-describedby`, and announced. Server `invalid_input` field errors are mapped back to the same fields.
   - Above the submit button: "Khondi sends your trip details to an AI provider to generate your estimate." Submit: "Get my estimate".
   - **Submitting:** button disabled, `aria-busy` on the form, visible text "Getting your estimate…", announced politely.
   - **Result** (`BudgetEstimate`): a table with caption, one row per category (category, amount, basis), then the total row "Estimated trip total" with "AI estimate. Not a quote, a booking or a live price." beside it, then the budget comparison in words and numbers: "Under budget by $X", "Over budget by $X" or "On budget". Never colour alone. Then "Assumptions" and "Not included" lists. A "Change trip details" button returns to the filled form.
   - **Error states,** each replacing any earlier result. No sample or fixture amounts are ever shown as a fallback:
     - `limit_reached` / `daily`: "You've reached today's estimate limit." plus the reset time in the visitor's local time.
     - `limit_reached` / `in_flight`: "An estimate is already running. Wait for it to finish, then try again."
     - `provider_unavailable` / `paused`: "Estimates are paused for now. Please try again later."
     - other `provider_unavailable`: "The estimate service is unavailable right now." with a "Try again" button.
     - `estimate_incomplete`: "We couldn't complete this estimate." with "Try again".
     - `unauthenticated` (session expired): "Your session has ended. Sign in again to get your estimate." with a link to `/login?redirect_url=%2Fbudget`. Form values stay in memory and are never stored.
   - Nothing is written to `localStorage`, `sessionStorage` or cookies by Khondi code.
4. **Entry points:**
   - `/home`: add a "Get an AI trip estimate" link button to `/budget` in the hero actions, alongside the existing CTAs.
   - `/plan` (P3): below the sample results, one secondary link "Get an AI trip estimate" to `/budget`, with the helper text "Sign in if prompted, then enter your trip details for a New Orleans estimate." Plain `href="/budget"`, no query string, no demo values passed, and no Clerk code on `/plan`.
   - The header and footer navigation are unchanged.
5. **Contract drift guard:**
   - Add `frontend/e2e/fixtures/budget-estimate.json`: a `BudgetEstimate` exactly as the API returns it with the T0021 fixture provider and a $3,000 budget.
   - Add error fixtures for each error code.
   - A backend pytest validates the success fixture against the API's `BudgetEstimate` model and each error fixture against the error shape. A frontend Vitest validates them against the zod schemas. If either side changes the contract, CI fails.
6. **Playwright** (CI with the Clerk secrets, run against the keyless build exactly as T0023 set up):
   - A small stub of the estimate API started by Playwright, with `API_BASE_URL` pointing to it. It requires a `Bearer` header, returns the fixture JSON, and selects each error case by the origin value, mirroring the T0021 fixture origins.
   - Cases:
     - signed out, `/budget` → `/login?redirect_url=%2Fbudget`, then signing in returns to `/budget`;
     - signed-out `POST /api/budget` → 401 JSON;
     - signed-in success, with the table, total, label, comparison and lists, at budgets below, equal to and above the total;
     - each error state, with its exact message and no amounts shown;
     - session expiry: sign out in the same browser context, then submit → session-ended message;
     - client validation errors;
     - keyboard-only completion;
     - 320px with no overflow;
     - axe clean in the empty, error, submitting and result states;
     - the `/plan` link is present and keyboard reachable, `/plan` makes no Clerk request and sets no cookie, and following it signed out ends at `/login?redirect_url=%2Fbudget`;
     - `/home` shows the new link;
     - keyless: `/budget` → 503 page and `/api/budget` → 503 JSON.
   - The real backend is not used here. The full browser → web → API path is T0026 (#96).

**Out of scope:** backend changes (the endpoint exists); the vendor adapter (T0025); storing trips; any real AI call; deployment.

## Acceptance criteria
1. Signed out: `/budget` → `/login?redirect_url=%2Fbudget`; after sign-in the visitor lands on `/budget`. `POST /api/budget` → 401 JSON without contacting the API.
2. A valid signed-in submission shows six category rows, "Estimated trip total", the AI-estimate label, the correct under, over or on comparison in words and numbers, and the assumptions and not-included lists.
3. Every API error code produces its specified message and action, with no amounts shown. An unreachable API, a timeout or an unknown answer shows the unavailable state.
4. Session expiry shows the session-ended message and a sign-in link back to `/budget`, and the form values are kept.
5. Client and server validation errors appear on the right fields and are announced.
6. `/plan` has the "Get an AI trip estimate" link and helper text below the results. It passes no values, and `/plan` still loads no Clerk code and sets no cookie.
7. `/home` links to `/budget`.
8. The contract fixtures pass both the backend Pydantic models and the frontend zod schemas.
9. Axe clean, keyboard usable and no overflow from 320 to 1280px in every state.
10. Typecheck, lint, Vitest, build, the backend checks (for the new pytest), and Playwright on both projects pass, with real output in the handoff (Q10). CI `e2e` runs the signed-in cases against the keyless build.

## Dependencies
None new. Uses `@clerk/nextjs` and `@clerk/testing` from T0023 and `zod`.

## Risks and open questions
- Size: likely above 400 lines with tests. If the non-test code exceeds 400 lines, split it: PR 1 has the route handler, middleware and contract guard; PR 2 has the page, the entry links and their Playwright cases. Say so in the handoff.
- If `auth().getToken()` returns a token whose `azp` the API would reject in a hosted setup, that is configuration (`CLERK_AUTHORIZED_PARTIES`), not code; note it for T0026.

## Approval
Covered by ADR-0002 v2 (owner merge of #100), the owner's P1–P3 decisions on #94 (2026-12-03) and his instruction to start T0024. Codex records this in `02-approval.md`.
