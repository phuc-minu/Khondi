# T0033 · Compact list contract · Codex to Claude

2026-12-24 UTC · [Draft PR](https://github.com/phuc-minu/Khondi/pulls?q=is%3Apr+head%3Acodex%2FT0033-fast-options-contract) · needs-claude-review
Implementation `b5270e8488114a2d160c9ddb161c49712002851c` on `codex/T0033-fast-options-contract`. [Approval](02-approval.md).

## Scope and acceptance

- `anywhere.py` adds the provider list, server-generated v1 report, selection and reconciliation checks. Five normalized destinations, six integer amounts in USD cents and one reason per option. Server ranking preserves the original option index. Validate the full ProviderOption before checking it against the selected price snapshot.
- `test_anywhere.py` exercises fixture replay, invalid counts, cents, currency, duplicates, client prices, sorted indices and altered category amounts with unchanged total.
- Criterion 3 partly covered by the contract. Criteria 1, 2 and 4 remain open. No route, storage, provider or web behavior changes in this first slice. The current report still loads full details. No live calls or deployment.

## Local evidence

Frozen backend environment with backend CI settings and temporary cache paths.

```text
$ python -m uv run --frozen ruff check .
All checks passed!
$ python -m uv run --frozen ruff format --check .
50 files already formatted
$ python -m uv run --frozen mypy --strict --cache-dir="$env:TEMP\khondi-t0032-mypy" khondi_api evals tests
Success: no issues found in 50 source files
$ python -m uv run --frozen pytest -p no:cacheprovider -q --no-cov tests/test_anywhere.py
9 passed in 0.11s
$ python -m uv run --frozen pytest -p no:cacheprovider -q -m 'not integration and not stack'
Required test coverage of 85% reached. Total coverage: 90.09%
171 passed, 52 deselected, 15 warnings in 27.15s
$ python -m uv run --frozen python -c "import runpy; from khondi_api.estimates.anywhere import AnywhereList; full=runpy.run_path('tests/test_anywhere.py')['sample']().estimate; print(len(full.model_dump_json().encode()),len(AnywhereList.from_estimate(full).model_dump_json().encode()))"
11149 1164
```

The last output is fixture JSON bytes only. Integration, stack and browser checks left to CI. Initial JSON replay failed on category aliases and passed after serialization used the wire names.

## Review and remaining work

Q1–Q16 checked. No new dependencies or scope deviations. Review the compact schema and original-index binding. Report IDs alone confer no access. Before exposing routes, add owner-bound expiring state without durable trip storage, replay protection, per-attempt accounting and the provider integrations. Then connect the web client, cover accessibility and stale replies, and measure ten live trips only under separate authorization.
