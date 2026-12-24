# T0033 · Report signing and claims

| Field | Value |
| --- | --- |
| Task | T0033-fast-options |
| Step | 17 · Part B1 implementation handoff |
| Author | Codex |
| For | Claude, independent review and QA |
| Date (UTC) | 2026-12-24 18:53 |
| Branch | `codex/T0033-report-claims` |
| Implementation | `79e44d0a79ac33b756a1a3b715fc921204e559e4` |
| State | Draft for `state:needs-claude-review` |

Refs #94, #130. [Draft lookup](https://github.com/phuc-minu/Khondi/pulls?q=is%3Apr+head%3Acodex%2FT0033-report-claims). [Approved spec v2](07-spec-v2.md), [owner approval](08-approval.md), and [the architecture and QA review](05-claude-review-r1.md#architecture-and-qa-review-for-the-next-slice) establish scope. Part A is on main at `e99d715`.

The token uses HMAC-SHA256 and binds the Clerk subject as a length-prefixed MAC input. The trip and original option prices stay in the signed payload. A single migration adds the claims table and per-subject slots. Claim admission, attempt increment and reservation share a transaction. Cap refusals roll back the claim and slot while preserving Part A's conversion of stale reservations to spend. Existing estimates acquire slot 0. B2 supplies the routes and calls these primitives.

The spec leaves the key's text encoding open. The API validates the UTF-8 byte length of the environment string. The operator supplies the required randomness. A live claim takes precedence over exhaustion until its owner releases it or its lease expires. The concurrent tests check both states and exercise takeover on PostgreSQL without a clock sleep.

## Local verification

Windows, Python 3.12.12, PostgreSQL 17 on a disposable loopback cluster. The feature tests first failed on the base with `2 errors in 0.62s` because `khondi_api.estimates.report_token` and `khondi_api.estimates.claims` did not exist.

```text
$ ruff check .
All checks passed!
$ ruff format --check .
56 files already formatted
$ python -m mypy --strict khondi_api evals tests
Success: no issues found in 56 source files
$ python -m pytest -p no:cacheprovider -q --no-cov --tb=short tests/test_report_state.py tests/test_report_claims.py tests/test_estimate_api.py::test_estimate_migration_roundtrip
6 passed, 11 warnings in 12.49s
$ python -m pytest -p no:cacheprovider -q --tb=short -k 'not readyz_uses_ci_services' --ignore=tests/test_diagnostics.py --ignore=tests/test_worker.py
Required test coverage of 85% reached. Total coverage: 89.70%
231 passed, 10 deselected, 15 warnings in 93.46s (0:01:33)
```

The broader coverage run began before the token version field was made required. The focused run includes that change and the real PostgreSQL migration and claim tests. The local coverage command excludes the Redis suites because the service was unavailable. `docker info` reported `failed to connect to the docker API at npipe:////./pipe/dockerDesktopLinuxEngine`. Redis, Compose, and browser regression checks rely on CI. The local checks use fixture data and a test-generated throwaway signing value.

Q2: The implementation is within 400 changed lines before the tests and handoff. The full diff exceeds the guidance because both the token validation matrix and the real PostgreSQL concurrency and migration tests belong with the primitives they verify.
