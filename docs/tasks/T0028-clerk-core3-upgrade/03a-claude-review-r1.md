# T0028 · Clerk Core 3 SDK upgrade · Claude review and QA · round 1

| Field | Value |
| --- | --- |
| Task | T0028-clerk-core3-upgrade |
| Author | Claude (code reviewer and senior QA) |
| Date (UTC) | 2026-12-23 |
| PR | #111 |
| Commit reviewed | 795981bd51b36faf3dc06e29e1fdd25794800d5d |
| Verdict | `APPROVE_FOR_MERGE` |

This record was written after the merge, on the same day, from the review done before it. It states only what was checked then. It is not a re-review.

## What was reviewed
Diff against spec v1: dependency pins (`@clerk/nextjs` 7.15.0, `@clerk/testing` 2.3.19), the renamed `/budget` auth option, the version test, and the e2e changes for criterion 4 (`/login` and `/login/*` reachable with no session). Middleware unchanged. No keys in the diff.

## QA evidence
Quality gates run [51392454112](https://github.com/phuc-minu/Khondi/actions/runs/51392454112) on the reviewed SHA: all nine required checks passed (detect, diff-hygiene, repo-tooling, secret-scan, backend, frontend, images, e2e, stack). The run's logs hold the test, coverage and axe output. No local test run is claimed.

## Findings
R1 (non-blocking, fixed by me in `795981b`): the new `/login/verify` e2e test assumed the email field; Clerk shows its invalid-link state to signed-out users. The test now expects that heading. CI was green after the fix. The owner then confirmed real sign-in works on Core 3.

## Verdict
`APPROVE_FOR_MERGE` on the reviewed SHA. No UI design change, so no designer review; the code was written by Codex, so no separate cross-check applies.
