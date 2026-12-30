# T0040 · Believable list prices · Codex rework · round 1

| Field | Value |
| --- | --- |
| Task | T0040-believable-prices |
| Step | 04 · Rework, round 1 |
| Author | Implementation sub-agent (this round run by Claude Opus 5.6, continuing the Codex implementation thread) |
| For | Claude (re-review) |
| Date (UTC) | 2026-12-30 23:54 |
| PR | #167 |
| Commit after rework | 0103af0c1e505d7e0053afdac40ab153cdbd0c39 (test fix; this file is in the next commit) |
| Responds to | Rework request for the [failed CI e2e job](https://github.com/phuc-minu/Khondi/actions/runs/52864413039/job/163654194672) on 6192ba9; no review file |
| State | `needs-claude-review` |

## Response to each finding

| ID | Action | Commit | Notes |
| --- | --- | --- | --- |
| CI e2e, `budget.spec.ts` | fixed | 0103af0c1e505d7e0053afdac40ab153cdbd0c39 | Test-only change |

**Cause.** The test "estimates below, at and above budget and retains the trip when editing" built each row name from the API category, so it looked for a "Local transport" row. The page correctly shows "Ground transport". The first round updated the breakdown-button test but missed this one.

**Fix.** Both tests now use one `displayedCategory` helper in `frontend/e2e/budget.spec.ts`. The row name is also anchored to its start, so the visible label itself must be "Ground transport", and the old label fails the test.

**Other tests checked.** A search of `frontend/` for both labels, `category`, `Breakdown for` and row-name lookups found no other test expecting the old label. The remaining "Local transport" uses are API data (fixtures, stub, response schema), the component's mapping, and the new helper; the API name is unchanged by the spec.

## Commands run and real output

CI failure on 6192ba9 (excerpt):

```text
Error: expect(locator).toContainText(expected) failed
Locator: getByRole('table', { name: 'Estimated trip costs' }).getByRole('row', { name: /Local transport/ })
Error: element(s) not found
  2 failed
    [desktop] › e2e/budget.spec.ts:138:1 › estimates below, at and above budget and retains the trip when editing
    [mobile] › e2e/budget.spec.ts:138:1 › estimates below, at and above budget and retains the trip when editing
  174 passed (5.7m)
```

Local checks (request-log lines and tool notices omitted):

```text
$ npm run lint
✔ No ESLint warnings or errors

$ npm run typecheck
> tsc --noEmit
(exit 0)

$ npm run test
 Test Files  17 passed (17)
      Tests  449 passed (449)
```

A temporary test, not committed, rendered the real `EstimateDetails` component with the e2e fixture in Chromium. It ran a copy of the fixed row assertion for all six categories, then repeated it with the label changed back to "Local transport" and required that to fail with "not found":

```text
 Test Files  1 passed (1)
      Tests  1 passed (1)
```

Its first run failed before any test ran, because the repository's Vitest config does not compile JSX. The passing run used a temporary config, also not committed.

**Not run here:** the signed-in Playwright test itself, which needs Clerk keys. CI must confirm it, including the steps after the row check that the failed run never reached. Backend checks were not rerun because no backend file changed. No live AI calls were made.

## Anything else changed

Only the T0040 row in `docs/tasks/INDEX.md`. No product code changed.
