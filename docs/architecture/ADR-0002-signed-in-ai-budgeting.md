# ADR-0002: Clerk sign-in and live AI trip budgeting

- Status: Proposed v2 (v1 plus review fixes: `/` in the middleware scope, atomic spend reservation, site-wide cookie copy). Needs the Product Owner's Gate 1 approval of this exact version (#95).
- Date: 2026-11-29
- Amendment 1 (proposed; approved only if its spec PR merges): [T0033 spec v2](../tasks/T0033-fast-options/07-spec-v2.md) changes §3, §5, §6, §7 and §8.
- Scope: epic #94 and its children #93, #95–#99
- Builds on: [khondi-architecture.md](khondi-architecture.md) (model-agnostic `LLMProvider` port, deterministic verifier), [ADR-0001](ADR-0001-azure-dev-prod.md) (internal API, Key Vault), T0002–T0008 (FastAPI, PostgreSQL, Redis, OpenTelemetry, stack tests), T0010–T0019 (public website)

## Context

Epic #94 asks for a signed-in traveler to enter origin, dates, party size and a budget and get an itemized New Orleans trip estimate, with its assumptions and the amount over or under budget. Sign-in uses Clerk (#93). The estimate comes from a real AI API called by FastAPI (#97, #98). The public website (landing, About, sample trip, `/plan` starter) stays available.

Three constraints shape the design:

1. **The hard boundary.** Sign-in, personal data, provider credentials, paid API calls and deployment all need the owner's explicit approval. This ADR asks for that approval in named, separate decisions, so approving the design does not approve spending money or deploying.
2. **Honest numbers.** The architecture already says the LLM never grades itself and totals are deterministic. An AI-generated cost is an estimate, not a quote. The server, not the model, adds up the money.
3. **The public site's promises.** Every public page today makes no remote request, sets no cookie, and its footer says so. Sign-in must not silently break that.

## Decision summary

| Area | Decision |
| --- | --- |
| Identity | Clerk, hosted UI components, **email verification code** as the only sign-in method at first (no passwords). Google sign-in is an optional owner decision (O2). |
| Where Clerk runs | Clerk middleware runs on `/` (redirect only) and the account routes `/login`, `/home`, `/budget` and `/api/budget`. Public pages (`/about`, `/plan`, `/trips/new-orleans-example`) load no Clerk code and run no Clerk middleware. A signed-in browser still sends Clerk's same-origin session cookie to them, so the site-wide footer copy must change (section 7). |
| Routing | `/` redirects: signed out → `/login`, signed in → `/home`. `/home` is the current landing page. `/budget` is the new signed-in planner. |
| API auth | The browser never calls FastAPI. A Next.js route handler forwards the Clerk session token as a bearer token; FastAPI verifies it **again**, networkless, before anything else. |
| AI provider | A replaceable `EstimateProvider` port with two adapters: `fixture` (CI and local) and one vendor adapter chosen by a small paid bake-off (O3). The default candidate is the cheapest model that passes the eval, not a fixed vendor. |
| Money | The model returns typed line items. Pydantic validates them, the server converts to integer cents, sums them and computes over/under. The model's own totals are ignored. |
| Limits | Per-account daily cap, a global monthly spend cap enforced by reserving each request's maximum cost atomically before the provider call, request timeout, max tokens. Exact numbers are an owner decision (O4). |
| Data kept | No trip inputs or results stored. A per-account usage counter (Clerk user ID and count per day) kept 30 days. Logs carry no prompts, inputs or tokens. |

## 1. Routes and navigation (#93, #99)

| Route | Who | Behavior |
| --- | --- | --- |
| `/` | everyone | Server redirect only: signed out → `/login`; signed in → `/home`. |
| `/login` | signed out | Clerk `<SignIn />` in the site shell, responsive and keyboard accessible. Signed-in visit → `/home`. Success → `/home` (or a validated `redirect_url`, below). Cancel or error leaves a usable page. |
| `/home` | signed in | Today's landing page content and CTAs, unchanged. Signed out → `/login?redirect_url=/home`. |
| `/budget` | signed in | The live planner form and results (#99). Signed out → `/login?redirect_url=/budget`. |
| `/api/budget` | signed in | Next.js route handler that calls FastAPI (section 3). Signed out → `401` JSON, never a redirect. |
| `/about`, `/plan`, `/trips/new-orleans-example` | everyone | Unchanged, public, no Clerk. |

- Header "Home" and the brand link go to `/home`. A signed-out visitor following them lands on `/login`, which is the behavior #93 asks for.
- The account routes get their own layout with `ClerkProvider` and a "Sign out" button. Sign-out ends the Clerk session and goes to `/login`.
- **Safe redirects.** `redirect_url` is accepted only if it is a relative path starting with a single `/` that is one of `/home` or `/budget`. Anything else (absolute URLs, `//host`, backslashes, encoded variants, unknown paths) falls back to `/home`. Unit tests cover each case.
- The `/plan` demo stays public and labeled as a demo. `/budget` is the live tool. Whether `/plan` later links to `/budget` is a product question (P3).

## 2. Clerk integration

**Frontend.** Add `@clerk/nextjs` (Q12: official SDK for the framework we use; alternatives below). `clerkMiddleware`'s `matcher` covers exactly `/`, `/login`, `/home`, `/budget` and `/api/budget`. `/` must be in it: the redirect calls `auth()`, which Clerk only allows on routes its middleware covers. `/` renders nothing and loads no Clerk script. Other public routes are outside the matcher and never touch Clerk. Configuration comes from the environment:

- `NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY` (public by design), `CLERK_SECRET_KEY` (secret, server only).
- `NEXT_PUBLIC_CLERK_SIGN_IN_URL=/login`, fallback redirect `/home`.

**Identity data minimization.** Khondi reads only the Clerk user ID (`sub`). It does not request, store or log email, name or profile data. Clerk holds the email address; that is the only personal data in the system, and it lives with Clerk under Clerk's terms. Clerk's own session cookies (`__session`, `__client_uat` and similar) are set only on the account routes.

**Alternatives considered.** Auth.js (we would own the email delivery, session storage and security fixes), Azure AD B2C / Entra External ID (heavier setup, fits ADR-0001 hosting but slower to build), Supabase Auth (adds a second database vendor). Clerk was the PM's recommendation in #93/#95 and has the least code for us to own. The trade-off is vendor lock-in for the user directory; the API depends only on a verified `sub`, so swapping later touches the web app and one verifier.

**Cost.** Clerk's free plan covers this MVP's scale. Third-party summaries in November 2026 quote a free allowance of 50,000 monthly retained users per app, with MFA and SSO on paid plans; the owner should confirm on clerk.com/pricing when creating the account (O1).

## 3. API boundary and session verification (#98)

```text
Browser ──(Clerk cookie, same origin)──▶ Next.js /api/budget
   route handler: auth() → signed in? else 401
   getToken() → short-lived session JWT
          ──(Authorization: Bearer <jwt>, internal network)──▶ FastAPI POST /v1/budget-estimates
                verify JWT → parse body → usage check → provider → validate → sum → respond
```

FastAPI verifies the token itself (defense in depth; the API must never trust the web tier blindly):

- **Networkless verification** with Clerk's PEM public key (`CLERK_JWT_KEY`), so no call to Clerk on each request. Use the official `clerk-backend-api` package's `authenticate_request` with `jwt_key`, `authorized_parties` set to the site's origins (`CLERK_AUTHORIZED_PARTIES`), and `accepts_token=["session_token"]`.
- Checks: signature, `exp`/`nbf` with small clock skew, `azp` in the allowed list. Missing, invalid or expired token → `401` with a typed error **before** parsing the body, counting usage or calling any provider. A test proves the provider fake is never invoked on each of these.
- A FastAPI dependency returns a `VerifiedAccount(subject: str)`. Only this value passes inward. The provider adapter never receives the token, the subject or any account data (#97).
- Alternative considered: PyJWT with the PEM key. Fewer transitive packages, but we would hand-maintain Clerk's claim rules. The official SDK wins; if its dependency set fails review, PyJWT is the fallback.

## 4. Budget estimate contract (#98, #99)

Request (`POST /v1/budget-estimates`), parsed with Pydantic, `extra="forbid"`:

| Field | Type | Rule |
| --- | --- | --- |
| `origin` | string | 2–80 characters, trimmed; a US city or airport as the traveler writes it |
| `destination` | literal | `"new-orleans"` only in this release (P2) |
| `start_date`, `end_date` | date | start ≥ today (America/Chicago), ≤ 365 days ahead; 1–14 nights |
| `adults` | int | 1–8 |
| `children` | int | 0–6 |
| `budget_usd` | int | whole dollars, 100–100,000 |

Response:

```text
BudgetEstimate
  estimate_id: UUID
  currency: "USD"
  budget_cents: int
  lines: [ { category: Flights | Lodging | Food | Local transport | Activities | Other,
             amount_cents: int ≥ 0, basis: str (≤ 200 chars, how it was estimated) } ]   # all six, once each
  total_cents: int            # computed by the server
  difference_cents: int       # budget − total; negative means over budget
  status: "under" | "on" | "over"
  assumptions: [str] (1–8, each ≤ 200 chars)
  not_included: [str] (0–8)
  generated_at: datetime
  label: "AI estimate. Not a quote, a booking or a live price."
```

- The provider is asked for structured output matching an internal `ProviderEstimate` schema: per category a dollar amount and a basis, plus assumptions. It is **not** asked for totals. The server rounds each amount to cents, rejects negatives, non-numbers, missing or duplicate categories and any single line above the request's own ceiling (10 × budget), and then sums.
- Typed errors (JSON `{code, message}`): `unauthenticated` 401, `invalid_input` 422 (field errors), `limit_reached` 429 (with reset time), `provider_unavailable` 503 (timeout, rate limit, 5xx), `estimate_incomplete` 502 (output failed validation after one retry). The UI has a state for each (#99). No error is ever turned into a made-up estimate (Q6).
- The OpenAPI schema is generated from the Pydantic models and a typed parser on the web side (zod, already a dependency) validates responses (Q7). The contract can unblock UI work before the endpoint exists.

## 5. AI provider adapter (#97)

```python
class EstimateProvider(Protocol):
    async def estimate(self, request: EstimateInput) -> ProviderResult: ...
```

- `EstimateInput` holds only trip fields (no identity). `ProviderResult` is either a parsed `ProviderEstimate` with usage (`input_tokens`, `output_tokens`, `model`, `latency_ms`) or a typed failure.
- **Adapters.** `FixtureEstimateProvider` replays recorded responses keyed by input, including malformed, timeout and rate-limit cases; it is what CI and local runs use (`ESTIMATE_PROVIDER=fixture`). One vendor adapter, selected by O3, uses that vendor's official Python SDK and its structured-output feature, called with a 20-second timeout, one retry on 429/5xx with backoff, and a fixed `max_tokens`.
- **Prompt.** One versioned system prompt in the repo (`prompt_version` recorded with usage). The traveler's free-text `origin` is passed as data inside the user message, never concatenated into instructions, and the output schema leaves no room for free-form text beyond the short `basis` and assumption strings.
- **Choosing the vendor (bake-off).** The architecture requires the runtime model to be chosen by evaluation, not assumed. Before the vendor adapter merges: run 20 fixed New Orleans cases (cheap, typical and impossible budgets; short and long trips; odd origins) against three candidates, the cheapest current tier from Anthropic, OpenAI and Google. Score each on schema-valid output rate, plausibility against the existing $3,000 example ranges, refusal rate, latency and cost per request. Pick the cheapest that has 100% schema-valid output after one retry and no implausible line. Estimated bake-off spend: under $5 in total. Running it needs O3 approval and the keys.
- **Cost per estimate.** About 2,000 input and 1,500 output tokens. At the published November 2026 rates for small models, e.g. Claude Haiku 5.5 at $0.10 / $0.50 per million tokens, one estimate costs about $0.001; mid-tier models cost about $0.02. Prices from other vendors conflicted across sources, so the bake-off records each vendor's price from its own pricing page on the day it runs.

## 6. Limits and spend control (#98)

- **Per account:** N estimates per UTC day (O4, proposed 20). Counter in PostgreSQL, table `estimate_usage(subject text, day date, count int, primary key(subject, day))`, incremented in the same transaction that admits the request. Over limit → `429 limit_reached` before the provider call.
- **Global monthly cap (O4, proposed $20/month), enforced by reservation.** A check against costs already incurred is not a ceiling: concurrent requests from different accounts could all pass it. So before each provider call the API reserves the request's **maximum** cost, which is `(input token ceiling × input price + max_tokens × output price) × (1 + retries)`, in one atomic statement on `estimate_spend(month, spent_microdollars, reserved_microdollars)`:
  `UPDATE estimate_spend SET reserved = reserved + :max WHERE month = :m AND spent + reserved + :max <= :cap`.
  No row updated → `503 provider_unavailable` with a "paused" message, and no provider call. After the call, success or failure, one statement moves the reservation into `spent` at the actual token cost and releases the rest. A reservation left by a crashed request is released by the daily worker job after 10 minutes. With this, total spend can never pass the cap. The owner should also set the same hard limit in the vendor's billing console as a second guard.
- Concurrency: one in-flight estimate per account (second request → 429).

## 7. Privacy, retention and logging

- **Stored:** `estimate_usage` (Clerk subject, day, count), deleted after 30 days by a daily worker job; `estimate_spend` (month, cost), no identity. Trip inputs and results are **not** stored in this release.
- **Logs and traces** (shared JSON logger, trace ID): estimate ID, outcome code, model, prompt version, token counts, latency, cost. Never the token, the subject in clear, the prompt, the origin, dates or the response. Where a log needs to correlate an account, it uses a keyed hash of the subject (`ACCOUNT_LOG_HASH_KEY`).
- **Vendor retention:** use an API account whose terms exclude training on API data (the default for the three candidates' paid APIs); request zero data retention only if the owner wants it, since it can restrict models.
- **Cookies notice.** Once sign-in exists, the footer line "This site doesn't use cookies or analytics, and the trip planner keeps your answers in your browser." is no longer true site-wide: Clerk's session cookie is set on the account routes and a signed-in browser sends it with every same-origin request, public pages included. The footer must change in T0023, in the same PR that adds Clerk, to copy that is accurate on every page, for example "Khondi uses cookies only to keep you signed in. No analytics." The claim we can still make is narrower: public pages load no Clerk code and work without signing in. The exact wording is a product decision (P4), and T0023 does not merge until it is decided. Tests that assert the old sentence are updated with it.

## 8. Configuration and secrets

| Name | Where | Secret |
| --- | --- | --- |
| `NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY` | web | no |
| `CLERK_SECRET_KEY` | web (server only) | yes |
| `CLERK_JWT_KEY` | api | no (public key), kept with config |
| `CLERK_AUTHORIZED_PARTIES` | api | no |
| `ESTIMATE_PROVIDER` (`fixture` or vendor name), `ESTIMATE_MODEL` | api | no |
| Vendor API key (e.g. `ANTHROPIC_API_KEY`) | api | yes |
| `ESTIMATE_DAILY_LIMIT`, `ESTIMATE_MONTHLY_CAP_USD`, `ESTIMATE_PRICE_*` | api | no |
| `ACCOUNT_LOG_HASH_KEY` | api | yes |

- **Local:** values in the git-ignored `.env`; `.env.example` lists names with empty or fixture values. `ESTIMATE_PROVIDER=fixture` is the default, so the stack runs with no paid key.
- **CI:** fixture provider, no vendor key. Backend tests sign their own JWTs with a throwaway RSA key generated in the test, so they need no Clerk account. Playwright's sign-in flow needs a Clerk **development** instance: its publishable and secret keys go into GitHub Actions secrets (owner action, O1), and Clerk's testing helpers sign in a test user. Until those secrets exist, the sign-in E2E cases are not added; nothing is skipped.
- **Hosted:** Key Vault references per ADR-0001. Nothing here authorizes provisioning or deployment.

## 9. UI states (#99)

The `/budget` page reuses the T0017 tokens, `.container`, `LinkButton` and the `/plan` form patterns. States: empty form, field validation (inline, announced), submitting (button disabled, `aria-busy`, no spinner-only feedback), result (category table first, then assumptions and not-included lists, the AI-estimate label, over/under shown in words and amount, never color alone), `limit_reached`, `provider_unavailable` with retry, `estimate_incomplete` with retry, session expired (link back to `/login?redirect_url=/budget`, form values kept in memory). Axe-clean in every state; no overflow at 320px.

## 10. QA plan (#96)

| Layer | What it proves |
| --- | --- |
| pytest unit | input validation edges; redirect allow-list; cents rounding and summing; every typed error; usage counter; spend reservation (concurrent requests near the cap never exceed it, release on failure, stale-reservation cleanup); provider never called on 401/422/429 or a failed reservation |
| pytest with fixture provider | malformed output → one retry → `estimate_incomplete`; timeout and 429 → `provider_unavailable`; spend accounting |
| Vitest | response parser, redirect validation, form state machine |
| Playwright (no Clerk) | public pages still make no remote request, set no cookie for a signed-out visitor and show the new footer copy; `/` and `/home` redirect signed-out visitors to `/login`; `/api/budget` returns 401 signed out |
| Playwright (Clerk dev instance, after O1) | sign-in → `/home`; signed-in `/` and `/login` → `/home`; Home navigation intact; `/budget` full flow with the fixture provider; sign-out → `/login`; expired session; keyboard only; 320px; axe in each state |
| Live smoke (separately authorized) | one real call per release through the chosen vendor, cost logged |

Claude QA records results against the exact head SHA, per the merge policy.

## 11. Implementation tasks

Each task gets a short spec under this ADR. Backend tasks can start right after approval; tasks marked † need the owner's Clerk keys.

| Task | Issue | Content | Needs |
| --- | --- | --- | --- |
| T0021 | #97 | `EstimateProvider` port, fixture adapter, prompt v1, schemas | ADR |
| T0022 | #98 | `POST /v1/budget-estimates`: JWT dependency (test keys), validation, usage and spend tables (migration), cents math, typed errors | T0021 |
| T0023 † | #93 | `@clerk/nextjs`, middleware on `/` and account routes, account layout, `/login`, `/home` move, `/` redirect, sign-out, redirect allow-list, site-wide footer copy, nav and test updates | O1, O2, P4 |
| T0024 † | #99 | `/budget` form and results, `/api/budget` route handler, all UI states | T0022 contract, T0023 |
| T0025 | #97 | Vendor adapter after the bake-off | O3 |
| T0026 † | #96 | Full signed-in E2E suite, release QA, live smoke | all above, live-smoke authorization |

## Owner decisions requested

- **O0 · Approve this ADR v2** (merge the PR). This approves the design only.
- **O1 · Clerk account.** Create a Clerk application (development instance first), confirm the plan and pricing, and put the keys in the local `.env` and in GitHub Actions secrets `CLERK_PUBLISHABLE_KEY` and `CLERK_SECRET_KEY`. Do not paste keys into chat or issues.
- **O2 · Sign-in methods.** Proposed: email verification code only. Add Google sign-in? (Adds an OAuth app and Google's consent screen.)
- **O3 · AI provider.** Approve the bake-off (under $5 spend) and provide one API key per candidate vendor you are willing to use, or name the vendor up front and skip the bake-off.
- **O4 · Limits.** Per-account daily limit (proposed 20) and global monthly cap (proposed $20), plus setting the same cap in the vendor's billing console.

Deployment of any of this, and any paid call outside the bake-off and the per-release smoke test, still needs its own authorization.

## Product questions (for the PM, via `state:needs-product-review`)

- **P1 · What the estimate means.** This ADR treats the numbers as an AI estimate with stated assumptions, clearly labeled, never a price. Confirm that is acceptable for the release, since live quotes (#14) are out of scope.
- **P2 · Destinations.** New Orleans only in this release, as #94 says, with any US origin. Confirm.
- **P3 · `/plan` and `/budget`.** Should the public demo invite visitors to sign in for a live estimate, or stay separate?
- **P4 · Cookie copy.** The site-wide footer line must change when sign-in ships (section 7). Approve its new wording. Blocks T0023.
