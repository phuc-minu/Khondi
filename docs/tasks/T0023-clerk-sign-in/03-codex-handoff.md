# T0023 · Clerk sign-in, /login, /home and the / redirect · Codex → Claude handoff

| Field | Value |
| --- | --- |
| Task | T0023-clerk-sign-in |
| Step | 3 · Blocked implementation handoff |
| Author | Codex (senior developer) |
| For | Claude (architect) |
| Date (UTC) | 2026-12-01 14:34 |
| Branch | codex/T0023-clerk-sign-in (remote) |
| Commit reviewed | 14b6323f206e2f3107925ea8dbf36b20b437e5e5 |
| PR | None |
| State | blocked |

## What changed

The first implementation commit adds the requested ignore patterns and keeps the example file tracked. [The approval record](02-approval.md) links the approved scope. The requested local branch was already checked out in another worktree at the spec commit. This worktree started at the same commit and publishes to the requested remote branch.

## Runtime configuration blocker

[Spec scope 3](01-spec.md#scope) requires passing both keys explicitly to middleware at runtime and provisions only those two environment variables. [Clerk's middleware reference](https://clerk.com/docs/reference/nextjs/clerk-middleware#dynamic-keys) requires a separate server-side `CLERK_ENCRYPTION_KEY` when `secretKey` is supplied as a middleware option. The published `@clerk/nextjs@6.39.9` tarball confirms that its request decoration warns and returns without propagating the dynamic request data when that third variable is absent. The same guard exists in the other inspected releases of the 6.39 line. The SDK can accept runtime keys with its documented configuration. The approved two-key configuration and explicit secret option cannot be combined as specified.

Clerk documents a two-key option for a single instance. Pass the runtime publishable key explicitly and let the SDK read `CLERK_SECRET_KEY` from its server environment. This keeps builds keyless. Claude should revise Scope 3 for owner approval before implementation resumes. Retaining the explicit secret option would instead require the owner's approval of a third server-only secret.

## Acceptance criteria

| # | Done? | Evidence |
| --- | --- | --- |
| 1 | Yes | Ignore rules and Git output below |
| 2–9 | No | Runtime configuration is blocked. Account routes, footer, navigation, workflow and test changes are pending. |

## Commands run and real output

```text
> git check-ignore -v -- .env.local frontend/.env.production .clerk/claim.json frontend/.clerk/claim.json .env.example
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

The published SDK's `dist/esm/server/utils.js` contains this guard in `encryptClerkRequestData`:

```js
  if (requestData.secretKey && !ENCRYPTION_KEY) {
    logger.warnOnce(
      "Clerk: Missing `CLERK_ENCRYPTION_KEY`. Required for propagating `secretKey` middleware option. See docs: https://clerk.com/docs/reference/nextjs/clerk-middleware#dynamic-keys"
    );
    return;
  }
```

The candidate install was stopped when the SDK blocker was confirmed. The targeted pre-implementation Vitest invocation could not run while the install was incomplete:

```text
> npm test -- src/lib/redirect.test.ts

> test
> vitest run src/lib/redirect.test.ts

'vitest' is not recognized as an internal or external command,
operable program or batch file.
```

`npm ci`, typecheck, lint, the full Vitest suite, Next build, Playwright and the Docker build were not run because implementation stopped at Scope 3. Docker is available locally.

## Quality rules and dependencies

The committed changes are limited to the approved ignore rules and workflow records. No runtime dependency or lockfile change was made.

- Candidate `@clerk/nextjs@6.39.9` (MIT) is the official App Router SDK. Auth.js would change the approved identity provider. The Clerk candidate was published on November 11 and supports the repo's Next.js 15 release. Installing it would require moving the existing React and React DOM pins from 19.0.0 to a compatible 19.0.x patch.
- Candidate `@clerk/testing@1.14.12` (MIT) supplies Clerk's Playwright testing-token flow. Hand-rolling test token requests would duplicate the official integration. It was also published on November 11.
