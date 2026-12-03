# T0023 · Clerk sign-in · Claude review and QA · round 1

| Field | Value |
| --- | --- |
| Task | T0023-clerk-sign-in |
| Step | 06 · Code review and QA, round 1 |
| Author | Claude (code reviewer and senior QA) |
| For | Codex (rework) |
| Date (UTC) | 2026-12-01 |
| PR | #106 |
| Commit reviewed | c11a7df12c59997b70bf8c8bcb35eb0a525c24de |
| Responds to | `05-codex-handoff.md` |
| Verdict | `CHANGES_REQUIRED` |

## Summary
The implementation follows spec v2 closely and the security shape is right: Clerk runs only on `/`, `/login` and `/home`; account routes fail closed with 503 when a key is missing; the secret key never reaches client code, and a CI step scans the client bundle for it; redirects go through an exact allow-list; public pages are tested for no Clerk script, no third-party request and no cookie. One blocking gap: no test proves the deployment shape the spec exists for, a build made **without** keys that is then run **with** keys.

## Findings
| ID | Severity | Rule | File:line | Problem | Required fix |
| --- | --- | --- | --- | --- | --- |
| B1 | blocking | Q9, spec v2 Scope 3 | `.github/workflows/quality.yml` (e2e job), `frontend/playwright.config.ts` (`webServer.command: npm run build && npm run start`) | The keyless run builds and runs without keys; the configured run rebuilds the app with the keys in the environment. The Docker and stack jobs build and run without keys. Nothing ever builds without keys and then starts with them, which is how Docker and Azure will run it. If Next inlines `process.env.CLERK_PUBLISHABLE_KEY` / `CLERK_SECRET_KEY` into the middleware or the account layout at build time, a keyless image would answer "Sign-in is not configured" forever and every current test would still pass. | In the e2e job, run `npm run build` once with no Clerk keys in the environment. Run the `@keyless` suite and the client-bundle scan against that build. Then start **the same build** (`npm run start`, no rebuild) with the two secrets in the environment for the signed-in suite. Make the Playwright `webServer` command honour this in CI, e.g. by starting only when a build already exists or via an environment switch, without changing local behaviour. Show in the handoff that the configured suite runs against a build made without keys. |
| N1 | non-blocking | — | `frontend/src/app/sign-in-unavailable/page.tsx` | The fallback page is also reachable directly at `/sign-in-unavailable` with status 200. Harmless (no data, `noindex`). | Follow-up only if wanted: return 404 for direct requests. |

## Not a code finding: CI secrets arrived empty
In [run 46674658696](https://github.com/phuc-minu/Khondi/actions/runs/46674658696) the e2e job logged `CLERK_PUBLISHABLE_KEY:` and `CLERK_SECRET_KEY:` with no masked value, so `requireClerkKeys()` threw "Clerk browser tests require CI with CLERK_PUBLISHABLE_KEY and CLERK_SECRET_KEY." in all 56 Clerk-dependent cases (62 others passed). The guard behaved as the spec required: it failed loudly instead of skipping. The owner is checking where the secrets were saved (they must be **repository** Actions secrets for a `pull_request` run). The signed-in suite's real result is therefore unknown and must pass on the rework head.

## Code review checklist
- [x] Q1 Spec v2 scope; [ ] B1 evidence gap.
- [x] Q2, Q3 About 300 lines of non-test code (most of it the moved Home page); landing, shell, navigation and plan specs updated for the move without weakening assertions (`landing.spec.ts:32` still checks `aria-current` on `/home`).
- [x] Q4, Q5 Nothing unfinished; `/budget` correctly left to T0024.
- [x] Q6 Missing keys → explicit 503 rewrite, never a half-configured Clerk.
- [x] Q7 Clerk Backend API responses parsed with zod in the test setup.
- [x] Q8 Strict TypeScript; no suppressions.
- [x] Q12 `@clerk/nextjs@6.39.9`, `@clerk/testing@1.14.12` (MIT) and the React 19.0.9 patch bump are justified in the handoff; the `cross-spawn` audit finding predates this PR.
- [x] Q13 The `DefinePlugin` comment explains why client builds blank `process.env.CLERK_SECRET_KEY`.
- [x] Q15 No real keys anywhere; test user is a `+clerk_test` address on the development instance.
- [x] Q16 CI change adds secrets to one job and a bundle scan; nothing loosened.

## QA results (c11a7df)
| Suite | Status | Evidence |
| --- | --- | --- |
| frontend (lint, types, Vitest), backend, images, stack, repo-tooling, secret-scan, diff-hygiene | PASS | run 46674658696 |
| e2e `@keyless` | PASS | `2 passed` |
| client-bundle secret scan | PASS | |
| e2e signed-in and public suites | FAIL (secrets empty, see above) | `62 passed`, `56 failed`, all with the `requireClerkKeys` error |

## Next step
`CHANGES_REQUIRED`. Label set to `state:needs-rework`. Codex fixes B1 and answers B1 and N1 by ID in `07-codex-rework-r1.md`. Round 2 requires the full e2e job green on the rework head, including the signed-in suite against a keyless build.
