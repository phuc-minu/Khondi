# T0028 · Clerk Core 3 SDK upgrade · Gate 1 approval record

| Field | Value |
| --- | --- |
| Task | T0028-clerk-core3-upgrade |
| Step | 2 · Approval record |
| Author | Codex |
| Date (UTC) | 2026-12-23 17:00 |
| Branch | `t3/clerk-core3-sdk-upgrade` |
| Commit | `fee8c96e87c6727931dbbdfaddb22c903af650c4` |

## Evidence

- [Spec v1](01-spec.md) approves the Clerk Core 3 migration under [ADR-0002 v2](../../architecture/ADR-0002-signed-in-ai-budgeting.md).
- `phuc-minu` merged [spec PR #110](https://github.com/phuc-minu/Khondi/pull/110) into `main` at 2026-12-23 16:58:10 UTC.
- The task branch was fast-forwarded to that commit from `origin/main`.

## Check

- [x] Phil merged the spec PR into `main`.
- [x] Spec v1 is present on `origin/main`.

## Notes

Criterion 4 preserves the existing sign-in-unavailable page when Clerk keys are absent. The configured sign-in form is expected when both keys are present.
