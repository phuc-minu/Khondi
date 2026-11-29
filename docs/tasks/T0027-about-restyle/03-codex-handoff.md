# T0027 · About page restyle · Codex → Claude handoff

| Field | Value |
| --- | --- |
| Task | T0027-about-restyle |
| Step | 3 · Implementation handoff |
| Author | Codex (senior developer) |
| For | Claude (code review and QA) |
| Date (UTC) | 2026-11-29 16:10 |
| Branch | codex/T0027-about-restyle |
| Implementation commit tested | fc9a8e00b3ffeb2366495ebf751d3bbc7afba03a |
| PR | [Draft PR for this branch](https://github.com/phuc-minu/Khondi/pulls?q=is%3Apr+head%3Acodex%2FT0027-about-restyle) |
| State | needs-claude-review |

## What changed

The About page uses the landing page's visual patterns and keeps the existing copy, links, heading order and StepList.
- [Page markup](../../../frontend/src/app/about/page.tsx) groups the existing content into named sections and adds a decorative hero panel.
- [Page styles](../../../frontend/src/app/about/page.module.css) compose the landing hero, section rhythm, card grid and closing band. The audience section stacks on mobile and uses two columns from 768px.
- [About browser tests](../../../frontend/e2e/about.spec.ts) check list semantics, card positions, hero visibility and accessibility attributes, and CTA destinations and dimensions.
- Fidelity screenshots: [1280px desktop](about-1280.png) and [375px mobile](about-375.png).

## Acceptance criteria

| # | Criterion | Done? | Evidence |
| --- | --- | --- | --- |
| 1 | Preserve title, headings and copy | Yes | About copy and structure assertions and source diff |
| 2 | Three semantic cards at the specified breakpoint | Yes | About layout tests at 320, 375, 768 and 1280px |
| 3 | Decorative art hidden from assistive tech, with local CSS and no network asset | Yes | About layout and cross-origin tests, CSS composition |
| 4 | Content aligns to the header and wraps without overflow | Yes | Shell alignment test at all four widths, About overflow test and mobile screenshot |
| 5 | Axe passes on desktop and mobile | Yes | About axe test in both projects |
| 6 | Both CTAs keep their destinations and at least 44px targets at 320px | Yes | About action test and example navigation test |
| 7 | Copy guards, footer sentence, link crawl and no remote requests | Yes | Navigation, shell and About tests |
| 8 | Required local checks and screenshots | Yes | Output below and linked screenshots |

## Commands run and real output

Port 3000 was occupied. The Playwright run used a temporary config on port 3127 with the repository's desktop and mobile projects and a CI-mode production build. Two temporary screenshot cases ran alongside the 94 suite cases. The screenshot test and local config are excluded from the commit. Local checks used the existing installation from a sibling worktree after verifying the identical lockfile and nonoptional package versions.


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
   Start at  08:08:08
   Duration  2.25s (import 55%, transform 36%, tests 7%, worker 2%)

```


```text
$ npm run build
  dest: 'C:\\Users\\phuct\\.t3\\worktrees\\Khondi\\t3-64eb273e-4868d4621d0c86d9\\frontend\\.next\\standalone\\node_modules'
}

Route (app)                                 Size  First Load JS
┌ ○ /                                      508 B         107 kB
├ ○ /_not-found                            995 B         104 kB
├ ○ /about                                 601 B         107 kB
├ ƒ /api/diagnostics/echo                  126 B         103 kB
├ ƒ /api/healthz                           126 B         103 kB
├ ƒ /plan                                27.9 kB         131 kB
└ ○ /trips/new-orleans-example             739 B         107 kB
+ First Load JS shared by all             103 kB
  ├ chunks/139-528dd105983cbdf3.js       46.7 kB
  ├ chunks/e9626ed6-205771d7e509c43f.js  54.2 kB
  └ other shared chunks (total)             2 kB


○  (Static)   prerendered as static content
ƒ  (Dynamic)  server-rendered on demand

```

The baseline used the original About markup and styles, which match origin/main. Mobile widths failed because the art element was absent. Tablet and desktop widths failed because the cards occupied a single column.

```text
$ npx playwright test -c playwright.about-local.config.ts e2e/about.spec.ts -g 'lays out'
  8 failed
    [desktop] › e2e\about.spec.ts:59:5 › about layout › lays out the feature cards and hero at 320px
    [desktop] › e2e\about.spec.ts:59:5 › about layout › lays out the feature cards and hero at 375px
    [desktop] › e2e\about.spec.ts:59:5 › about layout › lays out the feature cards and hero at 768px
    [desktop] › e2e\about.spec.ts:59:5 › about layout › lays out the feature cards and hero at 1280px
    [mobile] › e2e\about.spec.ts:59:5 › about layout › lays out the feature cards and hero at 320px
    [mobile] › e2e\about.spec.ts:59:5 › about layout › lays out the feature cards and hero at 375px
    [mobile] › e2e\about.spec.ts:59:5 › about layout › lays out the feature cards and hero at 768px
    [mobile] › e2e\about.spec.ts:59:5 › about layout › lays out the feature cards and hero at 1280px
```


```text
$ npx playwright test -c playwright.about-local.config.ts
  ok  1 [desktop] › e2e\about-fidelity.local.spec.ts:3:1 › captures the About page for fidelity review (699ms)
  ok  7 [desktop] › e2e\about.spec.ts:36:3 › about page › has no axe violations (757ms)
  ok 13 [desktop] › e2e\about.spec.ts:59:5 › about layout › lays out the feature cards and hero at 320px (277ms)
  ok 15 [desktop] › e2e\about.spec.ts:59:5 › about layout › lays out the feature cards and hero at 375px (298ms)
  ok 17 [desktop] › e2e\about.spec.ts:59:5 › about layout › lays out the feature cards and hero at 768px (294ms)
  ok 19 [desktop] › e2e\about.spec.ts:59:5 › about layout › lays out the feature cards and hero at 1280px (326ms)
  ok 20 [desktop] › e2e\about.spec.ts:83:3 › about layout › keeps both About actions reachable at 320px (178ms)
  ok 38 [desktop] › e2e\shell.spec.ts:44:3 › site shell › aligns header, main content and footer at all widths without overflow (1.6s)
  ok 47 [mobile] › e2e\about-fidelity.local.spec.ts:3:1 › captures the About page for fidelity review (450ms)
  ok 53 [mobile] › e2e\about.spec.ts:36:3 › about page › has no axe violations (933ms)
  ok 58 [mobile] › e2e\about.spec.ts:59:5 › about layout › lays out the feature cards and hero at 320px (273ms)
  ok 60 [mobile] › e2e\about.spec.ts:59:5 › about layout › lays out the feature cards and hero at 375px (292ms)
  ok 62 [mobile] › e2e\about.spec.ts:59:5 › about layout › lays out the feature cards and hero at 768px (331ms)
  ok 63 [mobile] › e2e\about.spec.ts:59:5 › about layout › lays out the feature cards and hero at 1280px (325ms)
  ok 65 [mobile] › e2e\about.spec.ts:83:3 › about layout › keeps both About actions reachable at 320px (303ms)
  ok 88 [mobile] › e2e\shell.spec.ts:44:3 › site shell › aligns header, main content and footer at all widths without overflow (1.6s)
  96 passed (41.4s)
```


```text
$ PYTHONUTF8=1 python scripts/check_diff_hygiene.py origin/main
Diff hygiene: no violations.
```


## Quality rules self-check

Q1–Q8 and Q11–Q16 follow the approved public-page scope, reuse existing code and preserve the repository gates. The layout regression cases and pasted output cover Q9 and Q10. The existing CTA, navigation and accessibility tests also cover preserved behavior.

- Exceptions: none.

## New dependencies

None.

## Deviations from the spec

None. The prepared local worktree started at the approved commit. The implementation is pushed to the requested remote task branch.

## Risks and known limits

The screenshots and local browser tests use Windows Chromium and system fonts. Claude should confirm wrapping and visual fidelity on the CI platform.

## Follow-ups (not in this PR)

None.
