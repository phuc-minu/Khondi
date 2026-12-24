# T0033 · Timeout accounting · Codex to Claude

2026-12-24 UTC · [Draft PR](https://github.com/phuc-minu/Khondi/pulls?q=is%3Apr+head%3Acodex%2FT0033-timeout-accounting) · needs-claude-review

Implementation `aa519d96bf7a444e93feb9a93d8203a481d2b709` on `codex/T0033-timeout-accounting`. [Approval](08-approval.md) for [§1](07-spec-v2.md) of v2, Refs #131.

## Changes and acceptance

- Both SDKs make one wire call per adapter invocation. The service retries transient errors and invalid output once. An input ceiling refusal is free. A timeout ends the request.
- The existing request reservation covers two attempts. Before each paid call the service accounts for all prior charges plus one maximum. Reported usage replaces that maximum. Unknown usage retains it.
- The route shields settlement during cancellation. PostgreSQL converts stale reservations into spend under the month lock.
- Unit tests cover both providers, named and blank input, and interruptions on either attempt. Connection reset simulates a disconnect at the provider boundary. The final cancellation test cancels the actual task.
- Integration tests use mock SDK transports, verify cap refusal after retained spend and exercise cancellation during settlement and stale accounting. Pending CI because the local Docker daemon is unavailable.

## Evidence

From backend, frozen environment and CI connection settings. Initial regression matrix on main before production edits:

```text
$ python -m uv run --frozen pytest -p no:cacheprovider -q --no-cov tests/test_estimate_accounting.py
24 failed in 0.62s
```

After implementation:

```text
$ python -m uv run --frozen ruff check .
All checks passed!
$ python -m uv run --frozen ruff format --check .
51 files already formatted
$ python -m uv run --frozen mypy --strict --cache-dir="$env:TEMP\khondi-t0032-mypy" khondi_api evals tests
Success: no issues found in 51 source files
$ python -m uv run --frozen pytest -p no:cacheprovider -q -m 'not integration and not stack'
Required test coverage of 85% reached. Total coverage: 89.89%
195 passed, 59 deselected, 15 warnings in 24.19s
```

## Limits and review

Q1–Q16 self-check complete. No new dependencies or scope deviations. Please review the retry boundary and settlement on cancellation. Unknown usage may overstate actual spend. Historical spend is unchanged. No live calls, migrations, secrets or UI changes. The signed report and claim ledger follow separately after this change merges.
