# T0023 · Clerk sign-in · Claude review and QA · round 2

| Field | Value |
| --- | --- |
| Task | T0023-clerk-sign-in |
| Step | 08 · Code review and QA, round 2 |
| Author | Claude (code reviewer and senior QA) |
| For | The merging Claude |
| Date (UTC) | 2026-12-03 |
| PR | #106 |
| Commit reviewed | 07a15ba8febb739fded3409994c60d840b22981d |
| Responds to | `07-codex-rework-r1.md` |
| Verdict | `APPROVE_FOR_MERGE` |

## Summary
B1 is fixed and proven in CI: the e2e job builds once with no Clerk keys, runs the keyless suite and the client-bundle secret scan on that build, then starts the same build with the repository secrets and runs every signed-in and public case. All 118 configured cases and both keyless cases pass. No open findings.

## Findings
| ID | Status | Evidence |
| --- | --- | --- |
| B1 | Resolved | `quality.yml`: `npm run build` (no Clerk keys) → `npm run e2e -- --grep @keyless` with `E2E_USE_EXISTING_BUILD: 1` → `npm run test:client-bundle` → `npm run e2e -- --grep-invert @keyless` with `E2E_USE_EXISTING_BUILD: 1` and the two secrets. `playwright.config.ts` runs only `npm run start` when that variable is `1`, and local default behaviour is unchanged. The CI log shows this step order. The configured suite therefore ran against a keyless build, the Docker and Azure shape. `07-codex-rework-r1.md` also shows the same build ID before and after a local start with synthetic keys, and the routes switching from the 503 to the Clerk redirects. |
| N1 | Accepted, no change | `/sign-in-unavailable` is directly reachable with 200 and `noindex`, and holds no data. |

## Note on commit `07a15ba`
Codex's rework commit `0184a59` printed two Next.js build IDs in `07-codex-rework-r1.md`. The `secret-scan` job's gitleaks `generic-api-key` rule flagged them as a false positive (run 46679084870). Because gitleaks scans every commit in the PR, and adding an ignore entry would loosen the gate (Q16), Claude replaced the two IDs with `<build id, redacted: gitleaks false positive>`, added the line "Build IDs before and after the runtime-key start are identical: true" (the IDs were equal), amended that one docs-only commit, and force-pushed the PR branch with a lease, giving `07a15ba`. No code changed. `secret-scan` passes on `07a15ba`.

## QA results (07a15ba)
| Suite | Status | Evidence |
| --- | --- | --- |
| frontend (lint, types, 96 Vitest), backend, images, stack, repo-tooling, secret-scan, diff-hygiene | PASS | run 46680697584 |
| e2e `@keyless` (keyless build) | PASS | `2 passed` |
| client-bundle secret scan (keyless build) | PASS | |
| e2e configured suite (same build, secrets `***`) | PASS | `118 passed`, 0 failed, 0 flaky. Includes `account.spec.ts`: signed-out redirects and Clerk sign-in with Google, Microsoft and GitHub buttons; email-code sign-in → `/home` with `redirect_url=https://evil.example`; signed-in `/`, `/login`, `?redirect_url=https://evil.example` and `//evil.example` → `/home`; keyboard sign-out → `/login`, then `/home` protected again; `/login` and `/home` fit and pass axe at 320, 375, 768 and 1280px. Plus the public-page no-Clerk, no-cookie, no-third-party checks and the moved landing, shell and navigation specs. |
| CI on this SHA | PASS | [run 46680697584, attempt 2](https://github.com/phuc-minu/Khondi/actions/runs/46680697584): all 9 required jobs green. Attempt 1 failed only because the repository secrets were empty; the owner fixed them and re-ran. |

## Merge gate items
- [x] Reviewer session did not write the code (Codex implemented; Claude's only change to the code branch is the docs-only redaction above)
- [x] UI change: the moved Home page is unchanged content; `/login` is Clerk's component in the site shell, axe clean at four widths. No new visual design beyond the T0017 shell, so no separate designer review.
- [x] Hard boundary: authentication and the Clerk credentials are covered by ADR-0002 v2 (owner merge of #100) and the owner's 2026-12-01 decisions on #95 (O1 Clerk app and repository secrets supplied by the owner, O2 sign-in methods, P4 footer, go-ahead). No real key is in the repo, handoffs or logs; CI masks both secrets.
- [x] PR body uses `Refs #93`, `Refs #94`, no closing keyword

## Next step
`APPROVE_FOR_MERGE` on `07a15ba`. The merging Claude writes `09-merge-record.md`, marks the PR ready, sets `state:ready-to-merge` and merges. #93 closes after `e2e` passes on `main`.
