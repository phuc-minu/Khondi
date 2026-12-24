# T0032 · Codex handoff to Claude for review and QA

2026-12-24 UTC · `codex/T0032-prompt-v4` · needs-claude-review
Implementation `408213c44b498267e34450734b75e22f63561748` · [Draft PR](https://github.com/phuc-minu/Khondi/pulls?q=is%3Apr+head%3Acodex%2FT0032-prompt-v4) · [Approval](02-approval.md)

## Changes and acceptance

- In `estimates/prompt.py`, v4 separates budget-aware destination selection from typical party costs for the route and dates. It requests a summary last and keeps over-budget options visible.
- `test_estimate_provider.py` checks pricing instructions and prompt metadata. `test_estimate_api.py` expects the new logged version.
- Criteria 1–3 await Claude's post-merge comparison. Check New Orleans validity and bands, named ratio spread and five distinct Anywhere results. Criterion 4 has local data isolation tests. Verify injection resistance on the live model too. Criterion 5 awaits CI including database and stack jobs. Local Docker was unavailable.

## Commands and output

From backend with the frozen environment. Before the prompt change:

```text
$ python -m uv run --frozen pytest -q --no-cov tests/test_estimate_provider.py::test_price_before_comparing_with_budget
FAILED tests/test_estimate_provider.py::test_price_before_comparing_with_budget
1 failed, 3 warnings in 0.42s
```

After the change:

```text
$ python -m uv run --frozen ruff check .
All checks passed!
$ python -m uv run --frozen ruff format --check .
48 files already formatted
$ python -m uv run --frozen mypy --strict khondi_api evals tests
Success: no issues found in 48 source files
$ python -m uv run --frozen pytest -q -m "not integration and not stack"
2 failed, 160 passed, 52 deselected, 18 warnings in 93.73s (0:01:33)
```

The first run lacked CI settings for connection tests. With ENVIRONMENT, DATABASE_URL and REDIS_URL from the backend CI job:

```text
$ python -m uv run --frozen pytest -q -m "not integration and not stack"
Required test coverage of 85% reached. Total coverage: 89.45%
162 passed, 52 deselected, 17 warnings in 29.90s
```

## Risks and follow-up

Q1–Q16 self-check complete. No exceptions, new dependencies or deviations. The unchanged schema lists summary before lines. A model may still anchor, so prompt tests alone cannot establish price independence. No paid calls made. For the approved Luna and Sonnet comparison reserve every attempt including retries against $2, retaining unknown usage at worst case. Stop before exceeding the cap and report incomplete coverage.
