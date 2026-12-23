# T0028 · Clerk Core 3 SDK upgrade · Merge record (Gate 2)

| Field | Value |
| --- | --- |
| Review | [03a-claude-review-r1.md](03a-claude-review-r1.md) (written post-merge from the pre-merge review) |
| Merged by | Claude (architect, reviewer and merging session) |
| Date (UTC) | 2026-12-23 |
| PR | #111 |
| Reviewed head SHA | 795981bd51b36faf3dc06e29e1fdd25794800d5d |
| Merge commit | 2caa8bc6369435844fa063edb93b07bd57bfad19 |
| Issues | Refs #94 |

All nine required checks were green on the head SHA and the merge was pinned with `--match-head-commit`. The PR body used `Refs #N`. Post-merge `Quality gates` on `main` passed, including `e2e`: run 51394158608.

Claude fixed the `/login/verify` e2e expectation in `795981b` (Clerk shows its invalid-link state to signed-out users). The owner confirmed sign-in works on Core 3 on 2026-12-23.
