# T0045 · Country question focus race · Codex → Claude handoff

| Field | Value |
| --- | --- |
| Task | T0045-flaky-country-test |
| Step | 3 · Implementation handoff |
| Author | Codex (senior developer) |
| For | Claude (code review and QA) |
| Date (UTC) | 2026-12-31 16:56 |
| Branch | `codex/T0045-flaky-country-test` |
| Commit reviewed | 8bb5baa2751d99347811166f732ca06f2c503028 |
| PR | [#188](https://github.com/phuc-minu/Khondi/pull/188) (draft) |
| State | `needs-claude-review` |

## What changed

In `frontend/e2e/anywhere.spec.ts`, changeTripDetails clicks the button and asserts origin focus before returning. This prevents the next fill from racing the planner's animation frame. The task records and index document the test correction.

## Acceptance criteria

| # | Criterion from #181 | Done? | Where |
| --- | --- | --- | --- |
| 1 | Assert origin focus after editing | yes | All nine Anywhere calls use the helper. Both budget.spec.ts calls already asserted focus. |
| 2 | Preserve application behaviour and test strength | yes | No source, timing, retry or configuration changes |

## Commands run and real output

The first lint and typecheck attempts started before npm ci finished and could not find next or tsc. Final output after installation in frontend follows.

```text
$ npm ci --ignore-scripts --no-audit --no-fund
added 377 packages in 1m
$ npm run lint
> lint
> next lint

`next lint` is deprecated and will be removed in Next.js 16.
For new projects, use create-next-app to choose your preferred linter.
For existing projects, migrate to the ESLint CLI:
npx @next/codemod@canary next-lint-to-eslint-cli .

✔ No ESLint warnings or errors
lint exit 0
$ npm run typecheck
> typecheck
> tsc --noEmit

typecheck exit 0
$ cd ..
$ python -X utf8 scripts/check_diff_hygiene.py origin/main
Diff hygiene: no violations.
hygiene exit 0
```

Isolated Chromium reproduction from frontend. This splits selection and insertion to force the focus race on a two-input page.

```powershell
@'
const {chromium,expect}=require('@playwright/test');
(async()=>{
 const browser=await chromium.launch();
 try {
 for(const guard of [false,true]){
 const p=await browser.newPage();
 await p.clock.install({time:new Date('2026-01-01')});
 await p.clock.pauseAt(new Date('2026-01-02'));
 await p.setContent('<input id="orig" value="Chicago"><input id="dest" value="Luxembourg (country)">');
 await p.evaluate(()=>requestAnimationFrame(()=>document.querySelector('#orig').focus()));
 const o=p.locator('#orig'),d=p.locator('#dest');
 if(guard){const focused=expect(o).toBeFocused();await p.clock.runFor(20);await focused}
 await o.fill('Chicago');
 await d.selectText();
 if(!guard)await p.clock.runFor(20);
 await p.keyboard.insertText('Luxembourg');
 console.log({guard,origin:await o.inputValue(),destination:await d.inputValue()});
 }
 }finally{await browser.close()}
})();
'@ | node
```

```text
{
  guard: false,
  origin: 'ChicagoLuxembourg',
  destination: 'Luxembourg (country)'
}
{ guard: true, origin: 'Chicago', destination: 'Luxembourg' }
```

## Quality rules self-check
Q1–Q16 checked. No exceptions.

## New dependencies
None.

## Deviations from the spec
None. Test-only scope per 02-approval.md.

## Risks and known limits
Signed-in Playwright was not run locally because Clerk test keys are unavailable. Claude QA should verify country questions including Luxembourg and Trinidad on the final CI head. The isolated check only demonstrates the timing mechanism.

## Follow-ups
None.
