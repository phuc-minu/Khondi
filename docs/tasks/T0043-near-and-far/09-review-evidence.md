# T0043 · Output behind the second review

| Field | Value |
| --- | --- |
| Task | T0043-near-and-far |
| Step | 9 · Evidence for [08-comparison-v2.md](08-comparison-v2.md) |
| Author | Claude |
| Date (UTC) | 2026-12-31 18:23 |
| Commit tested | `5675eb65333577ae5ddcea5695175ee4957b74a3` |
| Responds to | review comment on #190 |
| Issues | Refs #170 |

08 reported these checks without their output. I ran them again on the same commit, from `backend`. The results match.

```text
$ ruff check .
All checks passed!
$ ruff format --check .
63 files already formatted
$ mypy --strict .
Success: no issues found in 63 source files
$ pytest --no-cov -q tests/test_near_and_far.py tests/test_score_near_and_far.py
10 passed in 15.22s
```

Faults put in on purpose, one copy of `backend` each, running the same two test files. The first line has no fault.

```text
('control', '10 passed in 22.55s')
('median 25% strict', '1 failed, 9 passed in 25.70s')
('airfare vs any', '1 failed, 9 passed in 25.81s')
('places ignored', '1 failed, 9 passed in 25.80s')
('at-budget not fit', '1 failed, 9 passed in 25.12s')
('one mix enough', '1 failed, 9 passed in 24.88s')
('tie counts as gain', '1 failed, 9 passed in 25.37s')
('refused accepted', '1 failed, 9 passed in 25.43s')
('slow accepted', '1 failed, 9 passed in 24.68s')
('Detroit fits ok', '1 failed, 9 passed in 24.74s')
('anchorage near ignored', '1 failed, 9 passed in 24.74s')
('first folder open', '1 failed, 9 passed in 20.69s')
('folder reuse', '4 failed, 6 passed in 25.14s')
('paid path = first', '1 failed, 9 passed in 21.69s')
('Chicago 3000', '2 failed, 8 passed in 24.42s')
('cap raised', '1 failed, 9 passed in 24.48s')
```

Scoring the paid run stopped on the missing Anchorage lists (shortened):

```text
$ python -m evals.score_near_and_far <live-v2>
pydantic_core._pydantic_core.ValidationError: 1 validation error for Blind
options
  Field required
```

Totals from the paid run's `attempts.jsonl`:

```text
Counter({'accepted': 33, 'list_refused': 6, 'invalid_output': 1}) cost 0.005778 max s 4.06190937700012
```

The same gap exists in [04-comparison.md](04-comparison.md) for the first version. I did not rerun that commit: its instruction failed, was replaced, and never reached `main`. Treat its local check results as reported, not shown.
