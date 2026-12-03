# T0024 · Signed-in budget page · Claude review and QA · round 2

| Field | Value |
| --- | --- |
| Task | T0024-budget-page |
| Step | 06 · Code review and QA, round 2 |
| Author | Claude (code reviewer and senior QA) |
| For | The merging Claude |
| Date (UTC) | 2026-12-03 |
| PR | #107 |
| Commit reviewed | 12ebb6ec7ff1fbe57e6d120118df488c69e40dae |
| Responds to | `05-codex-rework-r1.md` |
| Verdict | `APPROVE_FOR_MERGE` |

## Summary
All four blocking findings are fixed at their root causes, which Codex established from the failing run's traces, and no test was weakened. The full e2e job is green with the Clerk secrets: the keyless suite and 130 configured cases pass, with no failures and no flaky results.

## Findings
| ID | Status | Evidence |
| --- | --- | --- |
| B1 | Resolved | Root cause: the pinned Clerk client provider calls `router.refresh()` on auth-state change; the RSC refresh of `/budget` hit the middleware, which redirected the signed-out visitor to `/login`, discarding the form. Fix: `/budget` moves out of the `(account)` group into `src/app/budget/page.tsx` with its own dynamic `ClerkProvider` that disables that refresh; middleware protection and `/api/budget`'s 401 are unchanged, so authorization is still enforced server-side. The regression test signs out in a second tab, submits, and checks the 401 message, the "Sign in again" link to `/login?redirect_url=%2Fbudget`, all six kept values and that the URL stays `/budget`. |
| B2 | Resolved | One alert kept; tests assert the inline error by field ID and `aria-describedby`, and the alert text separately. |
| B3 | Resolved | `/budget` and its h1 added to the crawler map, crawled signed in. |
| B4 | Resolved | Root cause: the test typed the code before Clerk's preparation call finished (Clerk HTTP 400 "You need to send a verification code before attempting to verify."). Both sign-in tests now await a successful preparation response and an enabled code input. No retries or skips added. |
| N1 | Resolved | `reuseExistingServer: !process.env.CI` restored for the web server. |
| N2 | non-blocking, follow-up | `src/app/budget/page.tsx` passes `__unstable_invokeMiddlewareOnAuthStateChange: false`, an undocumented Clerk client option, through an object spread that sidesteps the prop type check. Acceptable because Clerk is pinned to `6.39.9`, server-side auth is unaffected, the B1 regression test fails if an upgrade changes the behaviour, and the comment states why. Follow-up: replace it with a public Clerk option when one exists, and re-check it on every Clerk upgrade. |

## QA results (12ebb6e)
| Suite | Status | Evidence |
| --- | --- | --- |
| frontend (lint, types, 111 Vitest), backend (contract test included), images, stack, repo-tooling, secret-scan, diff-hygiene | PASS | [run 47175736670](https://github.com/phuc-minu/Khondi/actions/runs/47175736670) |
| e2e `@keyless` (keyless build) and client-bundle scan | PASS | `4 passed` |
| e2e configured (same keyless build, secrets `***`) | PASS | `130 passed`, 0 failed, 0 flaky. Covers signed-out `/budget` → login → back to `/budget`, `POST /api/budget` 401, success at budgets under, equal to and over the total, every error state with no amounts, session expiry with values kept, client and server field errors, keyboard-only completion, 320px, axe in each state, the `/plan` link with no Clerk request or cookie on `/plan`, the `/home` link, and the existing sign-in, shell and navigation suites. |
| Contract drift guard | PASS | Backend pytest and frontend Vitest both validate `e2e/fixtures/budget-estimate.json` and `budget-errors.json` |

## Merge gate items
- [x] Reviewer session did not write the code
- [x] UI fidelity: new page built from the existing T0017 tokens, `/plan` form styles and `LinkButton`; axe clean at all widths; copy matches the owner-accepted P1–P3 wording on #94
- [x] Hard boundary: authentication covered by ADR-0002 v2 and the owner's decisions; no real key in the repo; no real AI call (API stub in e2e, fixture provider in the backend)
- [x] PR body uses `Refs #99`, `Refs #94`, no closing keyword

## Next step
`APPROVE_FOR_MERGE` on `12ebb6e`. The merging Claude writes `07-merge-record.md`, marks the PR ready, sets `state:ready-to-merge` and merges. #99 closes after `e2e` passes on `main`.
