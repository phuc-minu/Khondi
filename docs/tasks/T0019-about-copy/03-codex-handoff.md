# T0019 · About trust text · Codex → Claude handoff

| Field | Value |
| --- | --- |
| Task | T0019-about-copy |
| Step | 3 · Implementation handoff |
| Author | Codex (senior developer) |
| For | Claude (code review and QA) |
| Date (UTC) | 2026-11-29 15:38 |
| Branch | codex/T0019-about-copy |
| Implementation commit tested | 7c76784d2146ac97ff07c80932d29e01145b95f0 |
| PR branch | [codex/T0019-about-copy → main](https://github.com/phuc-minu/Khondi/compare/main...codex/T0019-about-copy) |
| State | needs-claude-review |

## What changed

- `frontend/src/app/about/page.tsx` now says “a real-time price” in the About disclosure.
- `frontend/e2e/about.spec.ts` asserts the updated paragraph.
- `frontend/e2e/navigation.spec.ts` scans About without a disclaimer exception and retains the landing exception.

[Spec v1](01-spec.md) and the [delegated approval record](02-approval.md) cover the complete scope.

## Acceptance criteria

| # | Criterion | Done? | Evidence |
| --- | --- | --- | --- |
| 1 | The About disclosure uses the approved wording and the rest of the paragraph is unchanged. | Yes | About copy and exact paragraph assertion |
| 2 | The public-page scan covers the entire About page and rejects the old copy. | Yes | Navigation test and regression output below |
| 3 | The landing exception is retained and the existing navigation, About and axe tests pass. | Yes | Desktop and mobile Playwright output below |
| 4 | Typecheck, lint, unit tests, build and both Playwright projects pass. | Yes | Command output below |

## Commands run and real output

Frontend commands ran from `frontend/`. Port 3000 was already in use. An untracked copy of the Playwright config used port 3192, disabled server reuse and gave the server more startup time. The final run used the already-built output via the same `npm run start` server. Both project definitions and every test were used as committed.

The first regression attempt timed out during server startup. With the longer timeout, the new About assertion and the full-page scan both failed on the old copy as expected.

```text
$ npm run e2e -- --config playwright.t0019.local.ts --project desktop -g 'one h1' (first attempt)
> e2e
> playwright test --config playwright.t0019.local.ts --project desktop -g one h1

Error: Timed out waiting 60000ms from config.webServer.
```

```text
$ npm run e2e -- --config playwright.t0019.local.ts --project desktop -g 'one h1' (regression)
    Expected pattern: not /verified|live price|book now|guaranteed/i

  2 failed
    [desktop] › e2e\about.spec.ts:5:3 › about page › has the title, one h1 and h2 sections in order
    [desktop] › e2e\navigation.spec.ts:15:1 › all public pages keep distinct titles, one h1, and the approved claims and footer
  1 passed (41.2s)
```

```text
$ npm run typecheck
> typecheck
> tsc --noEmit
```

```text
$ npm run lint
> lint
> next lint

`next lint` is deprecated and will be removed in Next.js 16.
For new projects, use create-next-app to choose your preferred linter.
For existing projects, migrate to the ESLint CLI:
npx @next/codemod@canary next-lint-to-eslint-cli .

✔ No ESLint warnings or errors
```

```text
$ npm test
 Test Files  8 passed (8)
      Tests  81 passed (81)
   Start at  07:36:37
   Duration  1.16s (import 73%, transform 15%, tests 7%, worker 5%)
```

```text
$ npm run build
> build
> next build

   ▲ Next.js 15.5.29

   Creating an optimized production build ...
 ✓ Compiled successfully in 2.4s
   Linting and checking validity of types ...
   Collecting page data ...
   Generating static pages (0/9) ...
   Generating static pages (2/9)
   Generating static pages (4/9)
   Generating static pages (6/9)
 ✓ Generating static pages (9/9)
   Finalizing page optimization ...
   Collecting build traces ...

Route (app)                                 Size  First Load JS
┌ ○ /                                      507 B         107 kB
├ ○ /_not-found                            994 B         104 kB
├ ○ /about                                 349 B         107 kB
├ ƒ /api/diagnostics/echo                  126 B         103 kB
├ ƒ /api/healthz                           126 B         103 kB
├ ƒ /plan                                27.8 kB         131 kB
└ ○ /trips/new-orleans-example             745 B         107 kB
+ First Load JS shared by all             103 kB
  ├ chunks/255-73938ce8a8eac1ad.js       46.6 kB
  ├ chunks/4bd1b696-c023c6e3521b1417.js  54.2 kB
  └ other shared chunks (total)          2.01 kB


○  (Static)   prerendered as static content
ƒ  (Dynamic)  server-rendered on demand
```

```text
$ npm run e2e -- --config playwright.t0019.local.ts --project desktop --project mobile
Running 84 tests using 10 workers
  ok  8 [mobile] › e2e\about.spec.ts:5:3 › about page › has the title, one h1 and h2 sections in order (2.8s)
  ok  5 [desktop] › e2e\about.spec.ts:5:3 › about page › has the title, one h1 and h2 sections in order (3.3s)
  ok  6 [mobile] › e2e\navigation.spec.ts:15:1 › all public pages keep distinct titles, one h1, and the approved claims and footer (3.5s)
  ok  1 [desktop] › e2e\navigation.spec.ts:15:1 › all public pages keep distinct titles, one h1, and the approved claims and footer (4.0s)
  ok 13 [mobile] › e2e\about.spec.ts:21:3 › about page › shows About in header and footer and marks it current (1.2s)
  ok 15 [desktop] › e2e\about.spec.ts:21:3 › about page › shows About in header and footer and marks it current (1.2s)
  ok 19 [mobile] › e2e\about.spec.ts:29:3 › about page › links to the example trip (2.6s)
  ok 20 [desktop] › e2e\about.spec.ts:29:3 › about page › links to the example trip (2.3s)
  ok 17 [mobile] › e2e\navigation.spec.ts:34:1 › every public link reaches its page and any named anchor (4.3s)
  ok 18 [desktop] › e2e\navigation.spec.ts:34:1 › every public link reaches its page and any named anchor (4.3s)
  ok 26 [mobile] › e2e\about.spec.ts:36:3 › about page › has no axe violations (2.1s)
  ok 27 [desktop] › e2e\about.spec.ts:36:3 › about page › has no axe violations (2.5s)
  ok 35 [mobile] › e2e\about.spec.ts:42:3 › about page › has no horizontal overflow at 320px (636ms)
  ok 38 [desktop] › e2e\about.spec.ts:42:3 › about page › has no horizontal overflow at 320px (644ms)
  ok 40 [mobile] › e2e\about.spec.ts:48:3 › about page › makes no cross-origin requests (1.2s)
  ok 43 [desktop] › e2e\about.spec.ts:48:3 › about page › makes no cross-origin requests (1.3s)

  84 passed (33.4s)
```

```text
$ python scripts/check_diff_hygiene.py origin/main
Diff hygiene: no violations.
```

## Quality rules self-check

- Q1–Q3: The application and tests match the three scoped edits.
- Q4–Q8: The change is limited to text and test fixtures.
- Q9–Q10: The regression ran against the old copy before the application edit. Actual output is above.
- Q11–Q13: The existing copy, assertions and scan structure are used.
- Q14–Q16: The scoped changes do not involve logging, credentials, personal data or quality-gate settings.
- Exceptions: none.

## New dependencies

None.

## Deviations from the spec

None.

## Risks and known limits

Claude should verify the disclosure and the full-page scan, then run independent QA on the draft PR head.

## Follow-ups

None.
