# T0041 · Breakdown refusals · Codex → Claude handoff

| Field | Value |
| --- | --- |
| Task | T0041-getting-there |
| Step | 9 · Implementation handoff |
| Author | Codex (senior developer) |
| For | Claude (code review and QA) |
| Date (UTC) | 2026-12-31 16:12 |
| Branch | `codex/T0041-refusal-reasons` |
| Commit reviewed | [10ce64231fc6ac50d3c5459a5f947e752078d506](https://github.com/phuc-minu/Khondi/commit/10ce64231fc6ac50d3c5459a5f947e752078d506) |
| PR | [#180](https://github.com/phuc-minu/Khondi/pull/180) (draft) |
| State | `needs-claude-review` |

## What changed

Refs #169. [Approved fix brief](08-fix-brief.md) following [spec v1](01-spec.md) in #173.

- `anywhere.py` identifies existing card mismatches with typed errors.
- `anywhere_provider.py` classifies validation failures by location and type. Prompt v4 requires exact destination copying and describes combined travel.
- `anywhere_routes.py` logs one event per refused answer at retry time. Count retains the number of matching exclusions and otherwise equals one.
- `test_anywhere.py` exercises the retry loop with synthetic HTTP responses and checks prompt rules. `test_anywhere_api.py` expects v4.

| Code | Meaning |
| --- | --- |
| invalid_output | Unusable output or other validation failure |
| items_mismatch | Items do not sum to their category amount |
| wrong_categories | Missing, extra, duplicate or invalid categories |
| destination_changed | Destination differs under the existing normalization |
| amounts_changed | At least one category differs from the card |
| round_trip_excluded | The existing exclusion check matched |

## Acceptance criteria

| # | Criterion | Done? | Evidence |
| --- | --- | --- | --- |
| 1 | One code per refusal | partial | test_detail_refusal_records covers repeated failures. Existing test_recorded_toledo_detail awaits CI for round_trip_excluded. |
| 2 | Log privacy | yes | Exact extra fields, empty args, absent exception information and no chained validation error |
| 3 | Good answers, timeouts and outages | yes | No refusal events in all three cases |
| 4 | Fes mismatch then recovery | yes | The place case returns the second answer unchanged |
| 5 | Prompt and limits | yes | test_provider_list_schema_prompt_and_cost_ceiling measured 4,596 of 4,600 including the 1,024 allowance |
| 6 | Nine required checks | partial | Awaiting final-head CI |

## Commands run and real output

Backend virtual environment from the frozen lockfile. Output tails follow.

```text
$ python -m pytest tests/test_anywhere.py --no-cov -q --tb=no
8 failed, 18 passed in 7.44s
```

That was before implementation. Three readiness tests in the first broader run lacked local settings. The rerun used ENVIRONMENT=ci and synthetic DATABASE_URL and REDIS_URL on loopback ports 15499 and 16399 for mocked checks.

```text
$ ruff check .
All checks passed!
$ ruff format --check .
59 files already formatted
$ mypy --strict .
Success: no issues found in 59 source files
$ python -m pytest -m 'not integration and not stack and not fixture_stack' --no-cov -q --tb=line
252 passed, 165 deselected, 15 warnings in 21.53s
$ $env:PYTHONPATH="tests"; python -c "import test_anywhere as t,sys; sys.settrace(lambda f,e,a: trace); trace=lambda f,e,a: (print(len(f.f_locals['measured'].encode())+1024) if e=='return' and 'measured' in f.f_locals else None) or trace; t.test_provider_list_schema_prompt_and_cost_ceiling()"
3290
4027
4596
3674
4596
$ python -X utf8 scripts/check_diff_hygiene.py origin/main
Diff hygiene: no violations.
```

Integration, stack, fixture stack and full coverage gate — not run locally, reserved for isolated CI services. Playwright and live evaluation — not run, assigned to Claude for QA and post-merge evaluation respectively. Fake providers only.

## Quality rules self-check

Q1–Q16 checked. No exceptions.

## New dependencies

None.

## Deviations from the spec

None.

## Risks and known limits

Classification depends on the current model validator locations. With several defects the first recognized specific validation failure wins. No historical answer is available to diagnose the original failure.

## Follow-ups (not in this PR)

Claude to review and QA the exact head and perform the approved second run after merge.
