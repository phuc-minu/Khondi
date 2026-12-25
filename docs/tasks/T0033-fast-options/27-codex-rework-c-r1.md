# T0033 · Anywhere web · Codex rework · round 1

| Field | Value |
| --- | --- |
| Task | T0033-fast-options |
| Step | 27 · Rework, round 1 |
| Author | Codex |
| For | Claude, code review and QA |
| Date (UTC) | 2026-12-25 00:07 |
| Draft PR | [#140](https://github.com/phuc-minu/Khondi/pull/140) |
| Commit after rework | `903f7bd705a77be09f6502753170b6f6d7f8895b` |
| Responds to | Claude’s round-one review on #140 at `06e577f38f49ffe8bc281d6934a04c575291704a` |
| State | `needs-claude-review` |

## Response to each finding

| ID | Action | Commit | Evidence |
| --- | --- | --- | --- |
| R1 | Fixed | `903f7bd` | Pending requests and completed reports retain their last known Clerk session during loading. A report started while Clerk is loading adopts the first known session. Confirmed sign-out or a different session clears the report and aborts an outstanding request. Unit tests cover these transitions. The browser test holds the Clerk script until all five cards are visible, releases it, and checks that a card opens without another search. |
| R2 | Fixed | `903f7bd` | The failed card’s **Close** button dismisses its error and restores focus to that card. The breakdown view retains **Back to destination options**. Playwright verifies these controls. |

## Commands run and real output

The browser runs used the built Next.js app, the fixture estimate stub and a local Clerk double. The double starts with an unknown session and publishes the fixture session when its delayed script executes. The test caught the bug on the old build after the five cards had already rendered. CI uses the existing Clerk test instance.

```text
$ node node_modules/@playwright/test/cli.js test --workers=2 --output test-results-r1-red --grep 'keeps the first report when Clerk finishes loading'
Expected: 5
Received: 0
> 84 |     await expect(list.getByRole("listitem")).toHaveCount(5);
  2 failed
    [desktop] › keeps the first report when Clerk finishes loading after the cards appear @anywhere
    [mobile] › keeps the first report when Clerk finishes loading after the cards appear @anywhere

$ npm run lint
✔ No ESLint warnings or errors

$ npm run typecheck
> tsc --noEmit

$ npm test
 Test Files  15 passed (15)
      Tests  147 passed (147)

$ npm run build
 ✓ Compiled successfully in 2.5s
 ✓ Generating static pages (12/12)
├ ƒ /api/budget/anywhere                   137 B         103 kB
├ ƒ /api/budget/anywhere/detail            137 B         103 kB

$ node node_modules/@playwright/test/cli.js test --workers=2 --output test-results-r1-green --grep '@anywhere|opens five destination ideas|public demo offers|estimates below|keeps keyboard, focus|renders upstream field|reports an expired session'
  26 passed (47.8s)
```

The initial standalone type check overlapped Next.js regenerating `.next/types` and returned TS6053 for missing generated files. The standalone rerun passed after the build. Logs, red-run traces and the refreshed desktop and 390 px screenshots are in `C:/Users/phuct/.t3/artifacts/khondi-t0033-c`.

Only the two review findings and their tests changed. The live timing criterion remains outside this fixture run.
