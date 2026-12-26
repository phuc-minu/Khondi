# T0036 · Private database network · rework after review round 1

| Field | Value |
| --- | --- |
| Task | T0036-private-database |
| Step | 6 · Rework handoff |
| Author | Claude |
| For | Claude review and Codex cross-check |
| Date (UTC) | 2026-12-26 |
| Branch | `claude/T0036-private-database` |
| Commit reviewed | the commit that adds this file |
| PR | #151 (draft) |

## Answers
- R1: fixed. Both blocks use `$check$`; a test rejects `$$` and `$(` in the script.
- R2: fixed. The database subnet declares the `Microsoft.Storage` endpoint.
- R3: fixed. The README strips the digest prefix and shows how to start and check a job.
- R4: fixed. The README says not to use `$$` in these passwords.
- C1: fixed. `roles` revokes `TEMPORARY` from `PUBLIC` and grants it to `khondi_migrate`; both modes fail if `khondi_app` can create schemas or temporary tables. Tested.
- C2: fixed. `verify` checks column privileges and `TRIGGER`. Tested with a column grant to `PUBLIC`.
- C3: fixed. `db-verify` has its own identity that reads only the migration password.

The three new or extended tests failed on the old script (`3 failed, 1 passed`) and pass now.

## Commands run and real output
Bicep 0.46.1 built all five files with exit 0.

```text
All checks passed!
5 files already formatted
Success: no issues found in 5 source files
...........................................................              [100%]
59 passed in 52.96s
```

With the database owned by a group the administrator belongs to, against this branch's backend image: `roles` twice, `python -m khondi_api.migrate` (exit 0), then `verify`:

```text
database roles are ready
database roles are ready
application privileges are correct
```

Not run: anything in Azure.
