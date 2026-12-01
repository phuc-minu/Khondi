# T0023 · Clerk sign-in · Codex rework · round 1

| Field | Value |
| --- | --- |
| Task | T0023-clerk-sign-in |
| Step | 07 · Rework, round 1 |
| Author | Codex (senior developer) |
| For | Claude (re-review) |
| Date (UTC) | 2026-12-01 15:25 |
| Branch | `codex/T0023-clerk-sign-in` |
| PR | [#106 (draft)](https://github.com/phuc-minu/Khondi/pull/106) |
| Commit after rework | `737673a94aa6eb72a5c27296da06e92482977410` (workflow and Playwright changes) |
| Responds to | [Claude review and QA, round 1](06-claude-review-r1.md) |
| State | `needs-claude-review` |

## Response to each finding

| ID | Action | Commit | Notes |
| --- | --- | --- | --- |
| B1 | Fixed (Q9, spec v2 Scope 3) | `737673a94aa6eb72a5c27296da06e92482977410` | CI builds once without Clerk keys, runs the keyless Playwright cases, scans the built client assets, then starts the same build for the remaining cases with the two Actions secrets. Both CI Playwright steps set `E2E_USE_EXISTING_BUILD=1`. The default Playwright command still builds and starts. The synthetic restart below verified that middleware and the dynamic account layout already read runtime configuration. |
| N1 | Accepted as non-blocking | — | Direct requests to `/sign-in-unavailable` continue to return the public, `noindex` fallback with HTTP 200. A direct-request 404 is an optional follow-up outside this rework. |

## Commands run and real output

Frontend commands ran from `frontend/` with Node v24.19.0. The local install was interrupted while still downloading. The installed modules came from the previous T0023 worktree, whose Git lockfile blob matches this branch (`33dc9d24e57a71a2176b286466d8ab350c7ada3e`).

```text
> npm run typecheck
> typecheck
> tsc --noEmit

> npm run lint -- --max-warnings=0
> lint
> next lint --max-warnings=0
✔ No ESLint warnings or errors

> npm test
> test
> vitest run
 Test Files  9 passed (9)
      Tests  96 passed (96)
   Duration  1.61s (import 53%, transform 37%, tests 7%, worker 2%)
```

The following checks used a single build. The build ran with both Clerk variables unset and with `ENVIRONMENT=ci` and `API_BASE_URL=http://api:8000`. Port 3000 was occupied, so the browser run imported `playwright.config.ts` through a temporary config that changed the port to 3126. `CI=1` and `E2E_USE_EXISTING_BUILD=1` exercised the CI startup path.

```text
Clerk keys unset for build
> npm run build
> build
> next build
   ▲ Next.js 15.5.29
 ✓ Compiled successfully in 27.3s
 ✓ Generating static pages (9/9)
├ ƒ /home                                  738 B         144 kB
├ ƒ /login/[[...login]]                    452 B         140 kB
ƒ Middleware                              109 kB
Build ID: mlT8taQVuM7exdAGZOCTC

> npm.cmd run e2e -- --config .t0023-r1-playwright.config.ts --grep '@keyless' --workers 2
Build ID before Playwright: mlT8taQVuM7exdAGZOCTC
2026-12-01T15:23:35.040Z pw:webserver Starting WebServer process npm run start...
  ok 1 [desktop] › e2e\keyless.spec.ts:3:1 › account routes fail closed in the site shell @keyless (1.1s)
  ok 2 [mobile] › e2e\keyless.spec.ts:3:1 › account routes fail closed in the site shell @keyless (1.2s)
  2 passed (15.2s)
Build ID after Playwright: mlT8taQVuM7exdAGZOCTC
Build IDs before and after the runtime-key start are identical: true

> npm run test:client-bundle
> test:client-bundle
> node --test tests/check-client-bundle.mjs
✔ built client assets contain no Clerk secret names or key values (39.0693ms)
ℹ tests 1
ℹ pass 1
ℹ fail 0
```

An HTTP probe restarted that build with a synthetic `pk_test_` value encoding a reserved `.example` hostname and a synthetic `sk_test_` value. They were supplied only to the Next server process. The first two attempts explicitly bound to `127.0.0.1`. `/` and `/home` redirected, but `/login` timed out and then Next reported `Failed to proxy http://localhost:3126/login` with `ECONNRESET`. The rerun used Next's default binding and `localhost`, matching Playwright's local startup. Next emitted its standalone-output warning on `next start` and served all three requests.

```text
Build ID before runtime-key start: <build id, redacted: gitleaks false positive>
> node node_modules/next/dist/bin/next start --port 3126 (synthetic Clerk values supplied only to this process)
   ▲ Next.js 15.5.29
   - Local:        http://localhost:3126
 ✓ Ready in 1007ms
/ 307 /login
/home 307 /login?redirect_url=%2Fhome
/login 200
Login HTML contains the synthetic publishable key and omits the synthetic secret.
Build ID after runtime-key start: <build id, redacted: gitleaks false positive>
```

```text
> $env:PYTHONUTF8 = '1'
> python scripts/check_diff_hygiene.py origin/main
Diff hygiene: no violations.
```

The real configured Clerk suite was not run locally. It requires the development-instance secrets in GitHub Actions. The missing-secret failure in [the prior run](https://github.com/phuc-minu/Khondi/actions/runs/46674658696) remains an owner configuration item. Claude round 2 still requires the configured suite to pass in CI on the rework head.

## Anything else changed

The task index records this handoff.
