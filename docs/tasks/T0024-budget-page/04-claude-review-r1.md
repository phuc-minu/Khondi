# T0024 · Signed-in budget page · Claude review and QA · round 1

| Field | Value |
| --- | --- |
| Task | T0024-budget-page |
| Step | 04 · Code review and QA, round 1 |
| Author | Claude (code reviewer and senior QA) |
| For | Codex (rework) |
| Date (UTC) | 2026-12-03 |
| PR | #107 |
| Commit reviewed | ce4a567e2b3b67e50c0ab9d37e41ca2ce96ed6b2 |
| Responds to | `03-codex-handoff.md` |
| Verdict | `CHANGES_REQUIRED` |

## Summary
The code follows the spec well. `/api/budget` checks the session first, accepts only JSON, validates both directions, maps every transport failure to a typed 503 and logs only outcome and status. The page uses the agreed copy for every state, never shows fallback amounts, and manages focus and announcements. The `/plan` link is a plain `href`, and the contract guard checks the shared fixtures on both sides. CI ran with the Clerk secrets and found 6 failures in 4 tests ([run 47169967479](https://github.com/phuc-minu/Khondi/actions/runs/47169967479): 124 passed, 6 failed), so this round is not approvable.

## Findings
| ID | Severity | Rule | File:line | Problem | Required fix |
| --- | --- | --- | --- | --- | --- |
| B1 | blocking | spec Scope 3 (session expiry), AC 4 | `frontend/e2e/budget.spec.ts:181`; `frontend/src/components/BudgetPlanner.tsx` | After the session ends and the form is submitted, `getByLabel('Leaving from (U.S. city or airport)')` is not found: the page has left `/budget` (desktop, both attempts; the retry then timed out on "Get my estimate"). The spec requires the session-ended message on the open form with the values kept in memory. Most likely Clerk's client navigates when the session ends (`afterSignOutUrl` on the account `ClerkProvider`, or a session-change redirect), so the form and its values are lost. | Find the actual cause from the trace, not by guessing. Make the page stay on `/budget` with the values when a request returns `unauthenticated`. If Clerk itself redirects on session end, document what you observed. Keep values in memory only. Then make the test prove the message, the "Sign in again" link and the kept values. Do not weaken the assertion. |
| B2 | blocking | Q9 | `frontend/e2e/budget.spec.ts:153`; `BudgetPlanner.tsx` alert block | `getByText('Origin is invalid.', { exact: true })` resolves to 2 elements, because the alert's visually-hidden summary repeats each field message next to the inline field error (desktop and mobile). | Decide on purpose. Either keep the summary for screen readers and assert the inline error by its field (`#budget-origin-error`, or `aria-describedby` from the input), or stop repeating the field messages in the alert. Keep one clear announcement. |
| B3 | blocking | Q9, Q1 | `frontend/e2e/navigation.spec.ts:35` | The crawler follows the new `/budget` links from Home and `/plan`, but `/budget` is missing from its `headings` map, so `expect(heading, href).toBeDefined()` fails ("Received: undefined") on both projects. | Add `/budget` to the map with its h1, crawled signed in (as `/home` is), so the new links are verified, not skipped. |
| B4 | blocking | Q9 | `frontend/e2e/account.spec.ts:20` (mobile only, both attempts) | Email-code sign-in stopped at `/login/factor-one?redirect_url=…`. It passed on desktop and in T0023's runs, which points to the test typing the code before Clerk's code input is ready on mobile. Not caused by this PR, but CI must be green to merge. | Make the step wait for Clerk's code input to be visible and enabled (or type into each digit input) rather than focusing the first match immediately. Do not add retries or skip the mobile case. If it proves to be a Clerk-side issue, show the evidence. |
| N1 | non-blocking | Q3 | `frontend/playwright.config.ts` | `reuseExistingServer: !process.env.CI` was dropped from the web server, so local runs no longer reuse a dev server that is already running. CI is unaffected. | Restore it for the web server, unless there was a reason, which you should state. |

## QA results (ce4a567)
| Suite | Status | Evidence |
| --- | --- | --- |
| frontend (lint, types, 111 Vitest), backend (123 tests, 95.03%), images, stack, repo-tooling, secret-scan, diff-hygiene | PASS | run 47169967479 |
| e2e `@keyless` | PASS | `4 passed` |
| e2e configured (secrets `***`) | FAIL | `124 passed`, `6 failed`: B1–B4 |

## Next step
`CHANGES_REQUIRED`. Label set to `state:needs-rework`. Codex answers B1–B4 and N1 by ID in `05-codex-rework-r1.md`. This is round 1 of at most 2. Round 2 needs the full e2e job green on the rework head.
