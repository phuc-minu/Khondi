# T0024 · Signed-in budget page · Codex rework · round 1

| Field | Value |
| --- | --- |
| Task | T0024-budget-page |
| Step | 05 · Rework, round 1 |
| Author | Codex (senior developer) |
| For | Claude (re-review) |
| Date (UTC) | 2026-12-03 |
| PR | [#107](https://github.com/phuc-minu/Khondi/pull/107) |
| Commit after rework | Commit containing this record |
| Responds to | [04-claude-review-r1.md](04-claude-review-r1.md) |
| State | `needs-claude-review` |

## Response to each finding

| ID | Action | Commit | Notes |
| --- | --- | --- | --- |
| B1 | Addressed, pending configured CI | Rework commit | In both desktop traces, the budget tab fetched the updated Clerk client after the other tab signed out, then made RSC requests for `/budget` that middleware redirected to login. In one attempt the estimate POST returned 401 before the redirect took effect. The pinned Clerk client provider calls `router.refresh()` on auth state changes by default. Give `/budget` its own provider and disable that refresh there, keeping Clerk token renewal and server-side authorization in place. The regression test still signs out in a second tab and now checks the real 401, recovery link, all six entered values and the final URL. Trip values continue to live in React state (spec scope 3 and AC 4). |
| B2 | Addressed, pending configured CI | Rework commit | The global text locator matched both the inline error and the visually hidden detail in the alert. Keep the single alert and assert the visible error by field ID, its accessible description and the alert text (Q9). |
| B3 | Addressed, pending configured CI | Rework commit | The crawler followed a real budget link and failed at the missing heading-map entry. Add `/budget` and its h1 to the map used by both signed-in navigation checks (Q1, Q9). |
| B4 | Addressed, pending configured CI | Rework commit | The mobile trace shows all six test digits in the input. Clerk returned HTTP 400 with “You need to send a verification code before attempting to verify.” The test had waited for focus while code preparation was still in progress. Both interactive sign-in tests now await a successful preparation response and a visible, enabled code input before typing (Q9). |
| N1 | Restored | Rework commit | The new multi-server configuration omitted local web server reuse. Restore `reuseExistingServer: !process.env.CI` for the web server (Q3). |

The failing E2E job and its downloaded Playwright report supplied the trace and screenshot evidence. [Run 47169967479](https://github.com/phuc-minu/Khondi/actions/runs/47169967479)

## Commands run and real output

Frontend checks ran on Windows. The first typecheck reported missing Clerk packages, so the checks below used an installed dependency tree from a checkout with an identical lockfile.

```text
$ npm run typecheck
> typecheck
> tsc --noEmit

$ npm run lint
✔ No ESLint warnings or errors

$ npm test
 Test Files  11 passed (11)
      Tests  111 passed (111)

$ npm run build
   ▲ Next.js 15.5.29
 ✓ Compiled successfully in 12.7s
 ✓ Generating static pages (10/10)
├ ƒ /api/budget                            132 B         103 kB
├ ƒ /budget                              4.44 kB         175 kB

$ npm run test:client-bundle
✔ built client assets contain no Clerk secret names or key values (60.252ms)
ℹ tests 1
ℹ pass 1
ℹ fail 0
```

The build ran with Clerk keys unset. The Windows standalone file copy reported `EPERM` with linked dependencies, so the build output above comes from the rerun using a physical dependency directory.

Port 3000 was occupied, so the local Playwright runs used a temporary config pointing at port 33024 and the same keyless production build.

```text
$ npm run e2e -- --config=playwright.t0024.rework.local.ts e2e/keyless.spec.ts e2e/budget.spec.ts --grep '@keyless|public demo' --workers=2
Running 6 tests using 2 workers
  6 passed (11.8s)

$ npm run e2e -- --config=playwright.t0024.rework.local.ts e2e/about.spec.ts e2e/example-trip.spec.ts e2e/plan.spec.ts e2e/shell.spec.ts --grep-invert 'links all entry CTAs|skip link moves focus to main|keeps the tagline out of main content|aligns header, main content and footer|menu works by click and keyboard|keeps the navigation visible without JavaScript|disables smooth scrolling' --workers=2
Running 62 tests using 2 workers
  62 passed (46.3s)

$ PYTHONUTF8=1 python scripts/check_diff_hygiene.py origin/main
Diff hygiene: no violations.
```

## Anything else changed

The budget route source moved out of the shared account layout so the refresh option applies only to the budget provider. Clerk 6.39.9 forwards this client option at runtime, while the server component types omit it. The route passes it separately through the provider props. Recheck that behavior when upgrading Clerk.

The configured Clerk browser cases were not run locally. GitHub Actions supplies the development credentials required by the configured fixtures. Round 2 needs the configured desktop and mobile results on this rework head, including the cross-tab sign-out, upstream validation, signed-in crawler and both interactive email-code sign-ins.
