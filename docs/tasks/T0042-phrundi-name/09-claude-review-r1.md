# T0042 · Logo missing in the Docker image · Claude review and merge record

| Field | Value |
| --- | --- |
| Task | T0042-phrundi-name |
| Step | 9 · Code review, QA and merge gate for the logo fix |
| Author | Claude (wrote none of this code) |
| Date (UTC) | 2026-12-31 16:54 |
| PR | #185 |
| Commit reviewed | `57ebb3477bf5caaf94f164adddbe75911fe33154` |
| Responds to | [08-codex-handoff.md](08-codex-handoff.md) |
| Issues | Refs #172 |
| Verdict | `APPROVE_FOR_MERGE`, once every required check is green on the final head |

## How this got through
My review in [06](06-claude-review-r2.md) missed it. I had copied the `public` folder into that build by hand, so my check could not show that the Docker image leaves it out. CI tests the site outside Docker. After #178 merged, the owner's local copy showed the sign-in card without its logo.

## Review
No finding. One line copies `public` into the image before file ownership is set, and the `stack` job now fails if the image does not serve the logo.

| Check | Result |
| --- | --- |
| Image built by me from the reviewed commit, on a spare port, with the local copy's own settings | `/phrundi.svg` returns 200, `image/svg+xml` |
| Clerk sign-in and sign-up cards in that image, in a browser | The logo loads once on each |
| The image still runs as user 10001 | yes |
| New check fails without the fix | Shown in the handoff: 404 before, passed after |

## Merge gate
| # | Item | Holds |
| --- | --- | --- |
| 1 | Approved scope: restores criteria 4 and 6 of [spec v2](01-spec.md) | yes |
| 2, 3 | Independent Claude review and QA on the reviewed SHA | yes |
| 4 | Design: the approved logo, seen in place | yes |
| 5 | Codex cross-check: Claude wrote no code | n/a |
| 6 | Required checks green on the head, up to date | to confirm at merge |
| 7 | No open finding or thread | yes |
| 8 | Hard boundary untouched | yes |
| 9 | `Refs` only | yes |

After the reviewed commit, only this file and this task's INDEX row change.
