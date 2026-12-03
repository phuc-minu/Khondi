# T0023 · Clerk sign-in · Spec addendum (v2)

| Field | Value |
| --- | --- |
| Task | T0023-clerk-sign-in |
| Step | 04 · Spec addendum, v1 → v2 |
| Author | Claude (architect) |
| For | Codex (implementation) |
| Date (UTC) | 2026-12-01 |
| Spec version | v2 (this file wins over `01-spec.md` where they differ) |
| Responds to | `03-codex-handoff.md` (blocked at Scope 3) |

## Why
Spec v1 Scope 3 asked for both Clerk keys to be passed to `clerkMiddleware` as runtime options. Codex found, in Clerk's [dynamic keys](https://clerk.com/docs/reference/nextjs/clerk-middleware#dynamic-keys) documentation and in `@clerk/nextjs@6.39.9`'s published source, that a runtime `secretKey` option also requires a third server-only secret, `CLERK_ENCRYPTION_KEY`; without it the SDK warns and does not propagate the request data. Codex stopped as the spec instructed. That was the right call.

## Decision
Replace Scope 3 with the following. It keeps the approved design (no build-time key, two variables, fail closed) and needs no new secret, so no new owner approval is required.

**Scope 3 (v2) · Runtime configuration, no build-time key.**
- The web build and Docker image need no Clerk key; the `images` and `stack` CI jobs keep building from `.env.example`.
- **`CLERK_PUBLISHABLE_KEY`** (public by design) is read on the server at request time and passed explicitly as `publishableKey` to `clerkMiddleware` and to `ClerkProvider` in the dynamic (`force-dynamic`) account layout. Do not use `NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY`, which Next inlines at build time.
- **`CLERK_SECRET_KEY`** is **not** passed as an option. The Clerk SDK reads it from the server environment itself at request time. It is never referenced in client code and never prefixed `NEXT_PUBLIC_`. Add a test that the built client bundles (`.next/static`) contain neither the string `CLERK_SECRET_KEY` nor a value that looks like a secret key (`sk_test_` / `sk_live_`).
- No `CLERK_ENCRYPTION_KEY`.
- **Fail closed:** when either variable is missing or empty at runtime, the middleware does not invoke Clerk; `/`, `/login` and `/home` answer 503 with a short "Sign-in is not configured" page in the site shell, and public pages are unaffected. Test this with no keys set.
- Add both names to `.env.example` (empty) and pass both through `compose.yaml` to the `web` service.

**Risks and open questions (v2):** if the pinned SDK also cannot take `publishableKey` at runtime without a build-time key, stop again and report.

## Also confirmed
- The React and React DOM patch bump that `@clerk/nextjs@6.39.9` needs (from `19.0.0` to a compatible `19.0.x`) is in scope; record it in the handoff under Q12.
- The ignore rules (`3c70b51`) satisfy Scope 2 and acceptance criterion 1.

Everything else in `01-spec.md` is unchanged.
