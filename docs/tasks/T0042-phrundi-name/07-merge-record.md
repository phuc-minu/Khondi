# T0042 · Show the name Phrundi · Merge record

| Field | Value |
| --- | --- |
| Task | T0042-phrundi-name |
| Step | 7 · Claude merge gate |
| Date (UTC) | 2026-12-31 16:34 |
| PR | #178 |
| Reviewed head SHA | `9d49691d295c0885793696fb80be80bfa22cf07c` |
| Issues | Refs #172 |

The commit that adds this file changes only:

```text
M	docs/tasks/INDEX.md
A	docs/tasks/T0042-phrundi-name/06-claude-review-r2.md
A	docs/tasks/T0042-phrundi-name/07-merge-record.md
```

| # | Item | Evidence | Holds |
| --- | --- | --- | --- |
| 1 | Approved scope | [Spec v2](01-spec.md), #174. Phil confirmed on 2026-12-31 that phrundi.com is registered | yes |
| 2 | Independent Claude review | [06-claude-review-r2.md](06-claude-review-r2.md) | yes |
| 3 | QA on the reviewed SHA | Same file | yes, except browser and stack tests, which run in CI |
| 4 | Designer review | Same file, by Claude | yes |
| 5 | Codex cross-check | Claude wrote no code here | n/a |
| 6 | Required checks green on the head, up to date | Confirmed on the final head immediately before merging | to confirm at merge |
| 7 | No open blocking finding or thread | R1 fixed, R2 in #181 | yes |
| 8 | Hard boundary | The sign-in screen look and the Clerk rename are approved in spec v2. No key, domain, login method or user data changes | yes |
| 9 | `Refs` only | PR body checked | yes |

#172 stays open until `main` CI passes, the sign-in screen is checked and Phil confirms one real sign-in email.
