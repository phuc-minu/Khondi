# T0033 · Anywhere web and end-to-end tests · Codex handoff

| Field | Value |
| --- | --- |
| Task | T0033-fast-options |
| Step | 24 · Part C implementation handoff |
| Author | Codex |
| For | Claude, code review and QA |
| Date (UTC) | 2026-12-24 23:49 |
| Branch | `codex/T0033-anywhere-web` |
| Commit tested | `562a1ad7a753db8e9987053339c4852cd1c7070b` |
| Draft PR | [#140](https://github.com/phuc-minu/Khondi/pull/140) |
| State | `needs-claude-review` |

The owner approved [spec v2](07-spec-v2.md) through [#133](https://github.com/phuc-minu/Khondi/pull/133). See the [approval record](08-approval.md), [ADR-0002 amendment 1](../../architecture/ADR-0002-signed-in-ai-budgeting.md), and [#130 R4](https://github.com/phuc-minu/Khondi/issues/130). Part C was rebased onto `main` after the API merged in [#139](https://github.com/phuc-minu/Khondi/pull/139). The web UI uses the [T0017 design system](../T0017-design-shell/01-spec.md) and existing budget form and breakdown components.

## Implementation and evidence

| Criterion | Implementation and proof |
| --- | --- |
| Signed-in report and detail proxies | Shared session checks, JSON validation, request-size limits and typed responses. Trip bodies allow 4 KiB; the detail body allows 17 KiB with a 16 KiB token. Upstream timeouts are 6 s and 18 s. Proxy unit tests and keyless Playwright cases verify both routes, status mapping, no-store and content-free logging. |
| Five choices and named estimate | Blank or Anywhere goes through the report route. Cards retain the API’s budget order and map to the original option indices. Named trips use the original estimate path and presentation. The approved Anthropic fallback uses that path for blank trips as well, with the same provider value passed into local Compose’s web service. |
| Progressive breakdown and navigation | React announces loading beside the active card, keeps all five cards available during loading and moves focus to the breakdown heading on success. Back restores card focus. Browser tests verify one list call, one per new detail, and no duplicate calls on a repeated click, Back or cached reopen. |
| Errors and state lifetime | Inline tests cover expired, exhausted, in progress, limited, unavailable, paused and incomplete details. The list stays usable while individual requests settle. Browser checks cover the URL, cookies and storage for the fixture token. The browser tests verify that a late reply leaves the active selection and focus intact, that a new search uses a fresh report, and that a sign-out in another tab removes the results. |
| #130 R4 and responsive layout | Browser tests verify the AI estimate label and official visa, health and safety guidance before opening a breakdown. Keyboard and axe checks cover the desktop and mobile flows, including 320 px, 390 px and 1280 px. |

## Commands and output

Lint, type checking and Vitest ran independently in parallel. This is the production build and fixture browser output. The budget browser run exercises the built Next.js app with an HTTP estimate stub and an offline Clerk double. Its middleware verifies a throwaway local session using a fixture JWKS. The browser double supplies session events and simulates cross-tab sign-out. The committed CI tests use the existing Clerk test fixture.

```text
$ npm run lint
✔ No ESLint warnings or errors

$ npm run typecheck
> tsc --noEmit

$ npm run test
 Test Files  14 passed (14)
      Tests  139 passed (139)

$ npm run build
 ✓ Compiled successfully in 3.4s
 ✓ Generating static pages (12/12)
├ ƒ /api/budget/anywhere                   137 B         103 kB
├ ƒ /api/budget/anywhere/detail            137 B         103 kB

$ npm run test:client-bundle
✔ built client assets contain no Clerk secret names or key values (66.7647ms)
ℹ pass 1
ℹ fail 0

$ npm run e2e -- --grep '@keyless' --workers=4
  8 passed (10.4s)

$ node node_modules/@playwright/test/cli.js test --config final.config.ts --workers=3 --output test-results-budget-final --grep '@anywhere|opens five destination ideas|public demo offers|estimates below|keeps keyboard, focus|renders upstream field|reports an expired session'
  24 passed (51.2s)

$ node node_modules/@playwright/test/cli.js test --config final.config.ts --workers=2 --output test-results-public-recheck shell.spec.ts plan.spec.ts about.spec.ts landing.spec.ts example-trip.spec.ts navigation.spec.ts
  94 passed (52.0s)
```

The local fixture setup and raw logs are in `C:/Users/phuct/.t3/artifacts/khondi-t0033-c`. The existing landing anchor case failed on both widths when the fixture server stayed open across a rebuild. It passed after restart. An intermediate run with four workers reported one desktop axe target-size failure on the public planner. The full two-worker rerun passed.

## Screenshots

| State | Desktop | Mobile |
| --- | --- | --- |
| List | `C:/Users/phuct/.t3/artifacts/khondi-t0033-c/anywhere-1280-list.png` | `C:/Users/phuct/.t3/artifacts/khondi-t0033-c/anywhere-390-list.png` |
| Breakdown | `C:/Users/phuct/.t3/artifacts/khondi-t0033-c/anywhere-1280-detail.png` | `C:/Users/phuct/.t3/artifacts/khondi-t0033-c/anywhere-390-detail.png` |
| Expired report | `C:/Users/phuct/.t3/artifacts/khondi-t0033-c/anywhere-1280-error.png` | `C:/Users/phuct/.t3/artifacts/khondi-t0033-c/anywhere-390-error.png` |

## Review and limits

- Q2. The diff exceeds the 400-line guideline because it includes the shared proxy extraction, the moved estimate display, and the requested proxy, state and browser coverage. The production diff adds 379 net lines. The part stays together so Claude can review the web contract and its tests in one PR.
- The change adds zero dependencies. The local HTTP estimate stub uses synthetic report identifiers and runs independently of FastAPI. The diff covers web code, tests, one Compose web environment setting and task evidence.
- Verify the full hosted Clerk suite and upstream FastAPI integration on the PR head during Claude QA. The ten-trip live timing in spec v2 §8 remains unmeasured and requires separate authorization.
