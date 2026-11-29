# T0027 · About page restyle · Codex rework · round 1

| Field | Value |
| --- | --- |
| Task | T0027-about-restyle |
| Step | 05 · Rework, round 1 |
| Author | Codex (senior developer) |
| For | Claude (re-review) |
| Date (UTC) | 2026-11-29 16:15 |
| PR | [#102](https://github.com/phuc-minu/Khondi/pull/102) |
| Commit after rework | `ab0ef0ddae70a31d3fc174142a405925a24c009c` (implementation tested) |
| Responds to | [`04-claude-review-r1.md`](04-claude-review-r1.md) |
| State | `needs-claude-review` |

## Response to each finding

| ID | Action | Commit | Notes |
| --- | --- | --- | --- |
| F1 | Fixed | `ab0ef0d` | Added an original inline illustration of layered budget cards with teal `currentColor` strokes on the existing gradient. The SVG has `focusable="false"` and uses no external assets. The wrapper keeps `aria-hidden="true"` and the existing 768px visibility breakpoint. The layout test now requires a visible SVG at 768px and 1280px. |
| F2 | Follow-up recorded (Q11) | — | If a third page needs these section styles, move them into a shared component stylesheet. |

## Commands run and real output

The regression run used the review commit with the new assertion before the SVG was added. Port 3000 was occupied. Both browser runs used a temporary config on port 3129 with the repository's desktop and mobile projects and a CI-mode production build. The full run included two temporary screenshot cases. The local config and screenshot test are excluded from the commit.

Local checks reused an installation from a sibling worktree with an identical lockfile. Typecheck, lint and unit tests used a junction. The production build and full browser run used a local copy of the same installation.

Before the fix, each case reached the new assertion and reported the missing SVG. Output excerpt:

```text
$ npx --no-install playwright test -c playwright.about-local.config.ts e2e/about.spec.ts -g '(768|1280)px' --workers=2
Error: expect(locator).toBeVisible() failed

    Locator: locator('[data-testid="about-hero-art"]').locator('svg')
    Expected: visible
    Timeout: 5000ms
    Error: element(s) not found

  4 failed
    [desktop] › e2e\about.spec.ts:59:5 › about layout › lays out the feature cards and hero at 768px
    [desktop] › e2e\about.spec.ts:59:5 › about layout › lays out the feature cards and hero at 1280px
    [mobile] › e2e\about.spec.ts:59:5 › about layout › lays out the feature cards and hero at 768px
    [mobile] › e2e\about.spec.ts:59:5 › about layout › lays out the feature cards and hero at 1280px
```


After the fix:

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
> test
> vitest run

 Test Files  8 passed (8)
      Tests  81 passed (81)
   Start at  08:15:02
   Duration  1.42s (import 63%, transform 27%, tests 8%, worker 2%)
```


```text
$ npm run build
> build
> next build

   ▲ Next.js 15.5.29

   Creating an optimized production build ...
 ✓ Compiled successfully in 7.1s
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
┌ ○ /                                      505 B         107 kB
├ ○ /_not-found                            994 B         104 kB
├ ○ /about                                 589 B         107 kB
├ ƒ /api/diagnostics/echo                  126 B         103 kB
├ ƒ /api/healthz                           126 B         103 kB
├ ƒ /plan                                27.8 kB         131 kB
└ ○ /trips/new-orleans-example             745 B         107 kB
+ First Load JS shared by all             103 kB
  ├ chunks/255-73938ce8a8eac1ad.js       46.6 kB
  ├ chunks/4bd1b696-c023c6e3521b1417.js  54.2 kB
  └ other shared chunks (total)             2 kB


○  (Static)   prerendered as static content
ƒ  (Dynamic)  server-rendered on demand
```


```text
$ npx --no-install playwright test -c playwright.about-local.config.ts --workers=2
Running 96 tests using 2 workers
  ok  1 [desktop] › e2e\about-fidelity.local.spec.ts:3:1 › captures the About page for fidelity review (603ms)
  ok  2 [desktop] › e2e\about.spec.ts:5:3 › about page › has the title, one h1 and h2 sections in order (600ms)
  ok  3 [desktop] › e2e\about.spec.ts:21:3 › about page › shows About in header and footer and marks it current (347ms)
  ok  5 [desktop] › e2e\about.spec.ts:29:3 › about page › links to the example trip (468ms)
  ok  7 [desktop] › e2e\about.spec.ts:36:3 › about page › has no axe violations (830ms)
  ok 10 [desktop] › e2e\about.spec.ts:42:3 › about page › has no horizontal overflow at 320px (239ms)
  ok 11 [desktop] › e2e\about.spec.ts:48:3 › about page › makes no cross-origin requests (704ms)
  ok 13 [desktop] › e2e\about.spec.ts:59:5 › about layout › lays out the feature cards and hero at 320px (316ms)
  ok 15 [desktop] › e2e\about.spec.ts:59:5 › about layout › lays out the feature cards and hero at 375px (285ms)
  ok 17 [desktop] › e2e\about.spec.ts:59:5 › about layout › lays out the feature cards and hero at 768px (314ms)
  ok 19 [desktop] › e2e\about.spec.ts:59:5 › about layout › lays out the feature cards and hero at 1280px (313ms)
  ok 20 [desktop] › e2e\about.spec.ts:84:3 › about layout › keeps both About actions reachable at 320px (265ms)
  ok 47 [mobile] › e2e\about-fidelity.local.spec.ts:3:1 › captures the About page for fidelity review (431ms)
  ok 50 [mobile] › e2e\about.spec.ts:5:3 › about page › has the title, one h1 and h2 sections in order (333ms)
  ok 51 [mobile] › e2e\about.spec.ts:21:3 › about page › shows About in header and footer and marks it current (357ms)
  ok 52 [mobile] › e2e\about.spec.ts:29:3 › about page › links to the example trip (431ms)
  ok 53 [mobile] › e2e\about.spec.ts:36:3 › about page › has no axe violations (1.0s)
  ok 54 [mobile] › e2e\about.spec.ts:42:3 › about page › has no horizontal overflow at 320px (212ms)
  ok 55 [mobile] › e2e\about.spec.ts:48:3 › about page › makes no cross-origin requests (2.2s)
  ok 57 [mobile] › e2e\about.spec.ts:59:5 › about layout › lays out the feature cards and hero at 320px (327ms)
  ok 58 [mobile] › e2e\about.spec.ts:59:5 › about layout › lays out the feature cards and hero at 375px (374ms)
  ok 60 [mobile] › e2e\about.spec.ts:59:5 › about layout › lays out the feature cards and hero at 768px (434ms)
  ok 61 [mobile] › e2e\about.spec.ts:59:5 › about layout › lays out the feature cards and hero at 1280px (429ms)
  ok 64 [mobile] › e2e\about.spec.ts:84:3 › about layout › keeps both About actions reachable at 320px (283ms)
  96 passed (42.3s)
```


```text
$ PYTHONUTF8=1 python scripts/check_diff_hygiene.py origin/main
Diff hygiene: no violations.
```

## Anything else changed

Regenerated the [1280px desktop](about-1280.png) and [375px mobile](about-375.png) fidelity screenshots and updated the task index. The mobile capture is byte-identical because the art is hidden at that width.
