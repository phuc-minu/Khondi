# T0023 · Clerk sign-in, /login, /home and the / redirect · Gate 1 approval record

| Field | Value |
| --- | --- |
| Task | T0023-clerk-sign-in |
| Step | 2 · Approval record |
| Author | Codex (verifying before starting work) |
| Date (UTC) | 2026-12-01 14:30 |
| Branch | codex/T0023-clerk-sign-in (remote) |
| Spec commit | 73ef7fbbc48f137ca612658b66f576a626282c15 |
| State | in-progress |

## Evidence

- [T0023 v1](01-spec.md) records the owner's December 1 go-ahead for [issue #93](https://github.com/phuc-minu/Khondi/issues/93) and defines the approved authentication scope.
- Phil approved [ADR-0002 v2](../../architecture/ADR-0002-signed-in-ai-budgeting.md) by merging [PR #100](https://github.com/phuc-minu/Khondi/pull/100) on 2026-11-29 at 16:50:50 UTC.
- Issue #95 records [the development Clerk application and email code, Google, Microsoft and GitHub decisions](https://github.com/phuc-minu/Khondi/issues/95#issuecomment-7314008379) and [the approved cookie notice](https://github.com/phuc-minu/Khondi/issues/95#issuecomment-7314015831).

## Check

The kickoff explicitly identifies the owner-approved spec on the implementation branch. PR #100 carries the ADR on main. The December 1 implementation spec is still on the task branch.

`	ext
> gh pr view 100 --json mergedAt,mergeCommit,url
{"mergeCommit":{"oid":"d4c312b9b2d62c1acf0bbc9a5a3577a1ba1583d8"},"mergedAt":"2026-11-29T16:50:50Z","url":"https://github.com/phuc-minu/Khondi/pull/100"}
> git ls-remote --heads origin codex/T0023-clerk-sign-in
73ef7fbbc48f137ca612658b66f576a626282c15	refs/heads/codex/T0023-clerk-sign-in
`

## Notes

Authorization covers the authentication and cookie behavior in T0023. The owner keeps control of the Clerk dashboard, credentials and deployments.
