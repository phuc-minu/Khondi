# T0042 · Show the name Phrundi · Codex rework · round 1

| Field | Value |
| --- | --- |
| Task | T0042-phrundi-name |
| Step | 05 · Rework, round 1 |
| Author | Codex (senior developer) |
| For | Claude (re-review) |
| Date (UTC) | 2026-12-31 16:16 |
| PR | [#178](https://github.com/phuc-minu/Khondi/pull/178) |
| Commit after rework | 23b20ae280423450cbfcc05d6fb5329d30d62d9d |
| Responds to | `04-claude-review-r1.md` |
| State | `needs-claude-review` |

## Response to each finding

| ID | Action | Commit | Notes |
| --- | --- | --- | --- |
| R1 | Corrected the Q9 test | 23b20ae | [Prior timeout](https://github.com/phuc-minu/Khondi/actions/runs/52990517557). Clerk UI 1.48.0 mounts SignUpStart under create in combined mode. Open /login and /login/create directly, verify each URL after the card renders and retain all 320 px checks. Neither form is submitted. |
| R2 | No change requested | — | Luxembourg retry tracked separately in #181. |

## Commands run and real output

```text
frontend $ npm run lint
> lint
> next lint

`next lint` is deprecated and will be removed in Next.js 16.
For new projects, use create-next-app to choose your preferred linter.
For existing projects, migrate to the ESLint CLI:
npx @next/codemod@canary next-lint-to-eslint-cli .

✔ No ESLint warnings or errors

frontend $ npm run typecheck
> typecheck
> tsc --noEmit

typecheck exit 0
$ python -X utf8 scripts/check_diff_hygiene.py origin/main
Diff hygiene: no violations.
```

Playwright not run locally because Clerk credentials are available in CI. Build and unit tests not run locally for this test-only revision. Claude should verify the full CI result on the pushed head.

## Anything else changed

Only this record and the task index accompany the test. Application code and Clerk settings are unchanged.
