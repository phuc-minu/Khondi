# T0042 · Show the name Phrundi · Codex handoff

| Field | Value |
| --- | --- |
| Task | T0042-phrundi-name |
| Step | 3 · Implementation handoff |
| Author | Codex |
| For | Claude (code review and QA) |
| Date (UTC) | 2026-12-31 15:21 |
| Branch | `codex/T0042-phrundi-name` |
| Implementation commit | `10f56ba65d4995f1ff2daad05a3f017ffcf23f1b` |
| Base commit | 0d2f4c489de1baae6e9f669bafa32a904393a872 |
| State | needs-claude-review |
| Related issue | #172 |

## What changed

The web shell, page metadata, home, About, sample trip and AI estimate notice use Phrundi. The decorative mark and same-origin favicon use the approved P path.

Both Clerk providers share one appearance object. The installed React declarations for Clerk Next.js 7.15.0 support `variables.colorPrimary`, `variables.colorPrimaryForeground`, `options.logoImageUrl` and `options.logoPlacement`. The login page retains its existing card classes.

## Acceptance and verification

| Criteria | Evidence |
| --- | --- |
| 1–4 | Public Playwright checks cover visible copy, metadata, accessible names, shell landmarks and SVG. Signed-in Home and AI estimate assertions await CI. |
| 5 | Desktop and mobile projects check the 320 px controls, keyboard focus and Escape. Inspected the 320 px and desktop header, footer and standalone 32 px icon screenshots. |
| 6 | The 320 px Clerk sign-in and sign-up checks await CI with development instance credentials. |
| 7–8 | Production build, typecheck, lint, unit tests and keyless browser suites passed locally. Required GitHub checks await a published branch. |
| 9 | Claude verifies the application name on the Clerk screen after the rename. Phil verifies the real email. |

## Commands and output

```text
> npm run lint
✔ No ESLint warnings or errors

> npm run typecheck
> tsc --noEmit
[exit code 0]

> npm test
 Test Files  17 passed (17)
      Tests  449 passed (449)

> npm run build
   ▲ Next.js 15.5.29
 ✓ Compiled successfully in 12.5s
 ✓ Generating static pages (12/12)

> npm run e2e -- --config .t0042-playwright.config.ts about.spec.ts example-trip.spec.ts keyless.spec.ts shell.spec.ts budget.spec.ts plan.spec.ts --grep 'about.spec.ts|example-trip.spec.ts|@keyless|@public|is sticky|public demo|shows focused|shows the budget notes|prefills the sample|completes the flow|places the progress|offers the sample plan' --workers 3
Running 76 tests using 3 workers
  76 passed (39.5s)
```

The temporary Playwright config inherited both projects and started the production build on port 4310 because port 3000 was occupied. It was removed after testing. The first runs exposed an overly strict same-row assertion for controls with different heights and fractional alignment. The final test compares the vertical centers with a half-pixel tolerance.

## Quality and follow-ups

The diff stays within the approved web and handoff scope. It uses the existing brand components, metadata and Playwright fixtures, with no new dependency or quality-rule exception. The spec on main matches the approved v2 file. The frontend tree is identical to the tested tree. `git diff --exit-code ef294ca HEAD -- frontend` produced no output and exited 0. Signed-in and Clerk-screen checks await CI.
