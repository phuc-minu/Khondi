# T0043 · Mix nearby and farther places · Codex → Claude handoff

| Field | Value |
| --- | --- |
| Task | T0043-near-and-far |
| Step | 3 · Implementation handoff |
| Author | Codex (senior developer) |
| For | Claude (code review and QA) |
| Date (UTC) | 2026-12-31 16:43 |
| Branch | `codex/T0043-near-and-far` |
| Commit reviewed | [5e0f6b8fd06886d2a30923319405095144faadcb](https://github.com/phuc-minu/Khondi/commit/5e0f6b8fd06886d2a30923319405095144faadcb) |
| PR | [#184](https://github.com/phuc-minu/Khondi/pull/184) (draft) |
| State | `needs-claude-review` |

## What changed
Refs #170. [Spec v1](01-spec.md) and [approval](02-approval.md). Do not merge before the comparison passes.

- `anywhere_provider.py` adds the two approved sentences only to blank searches.
- `evals/near_and_far.py` derives v3 by removing that insertion, pairs searches and journals attempts. It calls the app prompt and list checks directly and mirrors the route retry decisions without database or quota operations.
- `test_anywhere.py` and `test_anywhere_api.py` check v4 and one-call all-driving acceptance. `test_near_and_far.py` pins both original instruction hashes from f5b97da and exercises fake runs, refusals, timeout, cancellation and cap.

## Claude run instructions
From backend with locked dependencies, use `python -m evals.near_and_far` for fixtures. It creates a fresh `~/.khondi/T0043/fake-<uuid>/`. For the single approved paid comparison, with OPENAI_API_KEY already supplied in the environment, run `python -m evals.near_and_far --live` once. It exclusively creates `~/.khondi/T0043/live/` outside the checkout.

1. Score shuffled `blind.jsonl` first per spec. Each ID has trip data and accepted options in report order with cents and budget status. Missing options indicate failure.
2. After scoring, join IDs to `key.jsonl` for versions and `attempts.jsonl` for chronological reservations and results. Check cumulative seconds per search, outcomes, answers, usage and microdollars. Unreported live calls count at maximum. A reservation without a result indicates interruption.
3. The comparison allows 95,480 microdollars after reserving 14,520 for six browser searches. At most 72 attempts consume 87,120. Never remove the run directory or repeat a paid run without owner approval, including after interruption. Retain the journal if the final blind export is incomplete.

## Acceptance criteria
| # | Criterion | Done? | Evidence |
| --- | --- | --- | --- |
| 1 | Prompt isolation | yes | Byte hashes and version assertions |
| 2 | Limits | yes | Longest blank 3,475 and country 4,027 including framing. Existing schema and cost tests |
| 3 | All-driving | yes | Exact minimum API test now counts calls |
| 4 | Regression | partial | Backend Anywhere tests below. Playwright widths, keyboard and axe not run locally because they require the separate stack. Claude QA and CI own these checks |
| 5 | Comparison | yes | Five fake tests below |
| 6 | CI | partial | Local results below. Final CI pending |
| 7 | Paid comparison | no | Not run. Claude only before merge |
| 8 | Browser timing | no | Not run. Claude only after merge and API restart |

## Commands run and real output
Backend with frozen dependencies. The initial subset lacked service settings. The full run used isolated PostgreSQL and Redis on 55443 and 56443. The readiness test overrides both URLs to localhost 5432 and 6379. Leave that check to CI. Two additional timeout and interruption cases ran separately after full suite collection.

```text
$ ruff check .
All checks passed!
$ ruff format --check .
61 files already formatted
$ mypy --strict .
Success: no issues found in 61 source files
$ python -m pytest -q -m "not integration and not stack and not fixture_stack" --cov --cov-fail-under=85
FAIL Required test coverage of 85% not reached. Total coverage: 69.30%
3 failed, 252 passed, 165 deselected, 15 warnings in 31.53s
$ python -m pytest -q tests/test_near_and_far.py tests/test_api.py --no-cov
FAILED tests/test_api.py::test_readyz_uses_ci_services - assert 503 == 200
1 failed, 19 passed, 11 warnings in 18.96s
$ python -m pytest -q tests/test_near_and_far.py --no-cov
5 passed in 5.99s
$ python -m pytest --cov --cov-fail-under=85
tests\test_anywhere.py ..........................                        [ 11%]
tests\test_anywhere_api.py ............................................. [ 22%]
..........................................                               [ 32%]
tests\test_anywhere.py                                     279      0   100%
tests\test_anywhere_api.py                                 608      3    99%
Required test coverage of 85% reached. Total coverage: 95.55%
FAILED tests/test_api.py::test_readyz_uses_ci_services - assert 503 == 200
==== 1 failed, 410 passed, 9 deselected, 30 warnings in 156.11s (0:02:36) =====
$ python -X utf8 scripts/check_diff_hygiene.py origin/main
Diff hygiene: no violations.
```

Measured with the existing longest-input fixture (80 U+0001 characters per place, maximum party, nights and budget) using `len(json.dumps([p.input(t),p.schema,p.instructions],ensure_ascii=False,separators=(",",":")).encode())+1024`.

```text
anywhere-list-v4 3475
country-list-v2 4027
```

## Quality rules self-check
Reviewed Q1–Q16. Q2 exceeds the target including evidence and approval records. The implementation and tests add 327 lines and form one comparison against the exact candidate.

## New dependencies
None. No migration.

## Deviations from the spec
None.

## Risks and known limits
The live guard covers a single home directory. Other machines cannot see it. The six trips still need human judgement. Please verify retry parity, spend accounting and blind results before any merge.

## Follow-ups (not in this PR)
None beyond the required review and live checks.
