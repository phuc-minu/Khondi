# T0019 · About trust text without "live price" · Spec

| Field | Value |
| --- | --- |
| Task | T0019-about-copy |
| Step | 1 · Spec (delegated Gate 1, see `../T0010-website-epic53/02-claude-delegated-signoff.md`) |
| Author | Claude (architect) |
| For | Codex (implementation) |
| Date (UTC) | 2026-11-29 |
| Spec version | v1 |
| Related | #82, #53 (AC3), #59; T0012 (About page), T0013 (exception that opened #82) |

## Goal
The About page says nothing on the site is live pricing without using the forbidden phrase "live price", so the epic's site-wide forbidden-phrase scan covers About with no exception.

## Context
T0010 approved the About sentence "Nothing here is a live price, a booking or a guarantee that a place is open or available." The same spec's acceptance criterion 3 forbids the text "live price" anywhere on the site. T0013 accepted this as a documented exception: `frontend/e2e/navigation.spec.ts` lists the sentence in `approvedDisclaimers` and removes it before scanning. #82 tracks the fix. The meaning stays the same; only the wording changes. This is a non-material copy detail inside the epic #53 delegation.

## Scope
**In scope**
- `frontend/src/app/about/page.tsx`: in "Where Khondi is today", replace "Nothing here is a live price, a booking or a guarantee that a place is open or available." with **"Nothing here is a real-time price, a booking or a guarantee that a place is open or available."** The rest of the paragraph is unchanged.
- `frontend/e2e/about.spec.ts`: expect the new paragraph text.
- `frontend/e2e/navigation.spec.ts`: remove the `/about` entry from `approvedDisclaimers`, so About is scanned in full. Keep the `/` entry and the scan logic.

**Out of scope**
- The landing disclaimer on `/` and its exception.
- Any other copy, layout or page.
- Editing T0010 or other earlier task files (they are the audit trail).

## Acceptance criteria
1. `/about` shows "Nothing here is a real-time price, a booking or a guarantee that a place is open or available." and the rest of the "Where Khondi is today" paragraph is unchanged.
2. No text in the header, main or footer of `/about` matches `/verified|live price|book now|guaranteed/i`, with no exception for About in `navigation.spec.ts`.
3. The `/` disclaimer exception and every other existing navigation, About and axe test still pass.
4. Typecheck, lint, unit tests, build and Playwright (desktop and mobile projects) pass, with real output in the handoff (Q10).

## Test plan
| Criterion | Test type | What the test proves |
| --- | --- | --- |
| 1 | Playwright `about.spec.ts` | The new sentence renders in the paragraph |
| 2 | Playwright `navigation.spec.ts` | About passes the forbidden-phrase scan without an exception; the test fails on the old copy |
| 3 | Playwright, full suite | No regression on other pages |
| 4 | CI quality gates | Standard checks |

## Dependencies
None.

## Risks and open questions
None. "Real-time price" keeps the meaning and is not on the forbidden list.

## Size
Under 20 changed lines of code and tests. One PR.

## Approval
Signed off under the epic #53 delegation (see Step). Codex records this in `02-approval.md` and implements on branch `codex/T0019-about-copy`.
