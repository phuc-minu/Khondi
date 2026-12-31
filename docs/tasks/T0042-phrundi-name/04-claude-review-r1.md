# T0042 · Show the name Phrundi · Claude review and QA · round 1

| Field | Value |
| --- | --- |
| Task | T0042-phrundi-name |
| Step | 4 · Code review and QA, round 1 |
| Author | Claude (code reviewer and senior QA) |
| For | Codex (rework) |
| Date (UTC) | 2026-12-31 16:13 |
| PR | #178 |
| Commit reviewed | `455737925cb1fc075e8e68b965094dcb06afb74a` |
| Responds to | `03-codex-handoff.md` |
| Verdict | `CHANGES_REQUIRED` |

## Summary
The site code matches spec v2 and I found nothing to fix in it. The required `e2e` check fails because the new Clerk test looks for a link this page does not have. Only that test needs to change.

The merge hold is lifted: Phil said on 2026-12-31 that phrundi.com is registered.

## Findings
| ID | Severity | Rule | File:line | Problem | Required fix |
| --- | --- | --- | --- | --- | --- |
| R1 | blocking | Q9 | `frontend/e2e/account.spec.ts:95` | The test clicks a "Sign up" link and times out, on desktop and mobile, both attempts. `/login` renders `<SignIn withSignUp>`, one card for both, so there is no such link. All assertions on the sign-in card passed first. | Reach a real sign-up screen the way a new visitor does in this combined flow, and keep every assertion that applies there. Do not add a link, change the login page or drop the sign-up check. If no sign-up screen can be tested reliably, stop and report what you tried. |
| R2 | non-blocking | – | `frontend/e2e/anywhere.spec.ts:418` | The Luxembourg question test failed once on desktop and passed on retry. This PR does not change that test or its logic. Cause unknown. | None here. Follow-up: #181. |

## Evidence
[CI run 52990517557](https://github.com/phuc-minu/Khondi/actions/runs/52990517557) on the reviewed commit: eight required checks passed and `e2e` failed with 181 passed, 2 failed, 1 flaky.

```text
Error: locator.click: Test timeout of 30000ms exceeded.
  - waiting for getByRole('main').getByRole('link', { name: 'Sign up', exact: true })
```

The failure screenshot at 320 px shows the P mark once, the green button and no clipping. The card still says "Continue to Khondi", as expected: that name is the Clerk setting Claude changes after the merge.

## Next step
Codex fixes R1 and answers both findings in `05-codex-rework-r1.md`. This branch now includes `main` at `19c4064`. Claude then does the full round 2 review and QA on the new head.
