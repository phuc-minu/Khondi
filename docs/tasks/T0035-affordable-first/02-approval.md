# T0035 · Show affordable places first · Gate 1 approval record

| Field | Value |
| --- | --- |
| Task | T0035-affordable-first |
| Step | 2 · Approval record |
| Author | Codex (verifying before starting work) |
| Date (UTC) | 2026-12-25 16:29 |
| Branch | `codex/T0035-affordable-first` |
| Base commit | `16f104159b1e8c33a5e3357d3c14579c03c2b4c6` |

## Evidence

- Approved spec v1 is in [01-spec.md](01-spec.md). Phil directed “merge #143 when green and start the speed fix” on 2026-12-25 and merged the spec on `main` at 15:49:58 UTC. [Spec PR #143](https://github.com/phuc-minu/Khondi/pull/143)
- The spec landed at `bf0c46e554fece4bd31559b4db9c92cfb723fdc8`. The T0033 speed fix landed at `16f104159b1e8c33a5e3357d3c14579c03c2b4c6` at 16:20:11 UTC. [Speed fix PR #145](https://github.com/phuc-minu/Khondi/pull/145)

```text
$ git fetch origin main
From https://github.com/phuc-minu/Khondi
 * branch            main       -> FETCH_HEAD
$ git merge-base --is-ancestor bf0c46e554fece4bd31559b4db9c92cfb723fdc8 origin/main
bf0c46e554fece4bd31559b4db9c92cfb723fdc8 ancestor exit 0
$ git merge-base --is-ancestor 16f104159b1e8c33a5e3357d3c14579c03c2b4c6 origin/main
16f104159b1e8c33a5e3357d3c14579c03c2b4c6 ancestor exit 0
$ git rev-parse origin/main
16f104159b1e8c33a5e3357d3c14579c03c2b4c6
$ gh api repos/phuc-minu/Khondi/pulls/143 --jq '{merged_by: .merged_by.login,base: .base.ref}'
{"base":"main","merged_by":"phuc-minu"}
```

## Check

- [x] Phil merged the spec PR into `main`.
- [x] The approved spec v1 is on current `origin/main`.

## Notes

The implementation follows spec v1. Validation uses fixtures and CI. Local verification excludes the running Compose stack and live provider calls.
