# T0032 · Estimate comparison runner · Codex handoff

| Field | Value |
| --- | --- |
| Task | T0032-prompt-v4 |
| Step | 6 · Implementation handoff |
| Author | Codex |
| For | Claude (review, QA and approved live comparison) |
| Date (UTC) | 2026-12-29 17:41 |
| Branch | `codex/T0032-comparison-runner` |
| Implementation commit | `2acc1409d531a5cf7042f6f861a0cf50f7004122` |
| PR | [Draft implementation PR](https://github.com/phuc-minu/Khondi/pulls?q=is%3Apr+head%3Acodex%2FT0032-comparison-runner) |
| State | `state:needs-claude-review` |

## Scope

Product review was skipped because #135 R4 is technical work under the approved T0032 spec, scope 3. The approval covers Claude's later local comparison at up to $2.00. This implementation and its tests made zero live model calls. [Issue #135](https://github.com/phuc-minu/Khondi/issues/135) · [Spec v1](01-spec.md) · [Gate 1 approval](02-approval.md)

The runner shares production's option validation, totals, ranking and 20-second attempt deadline. It retries transient and invalid or incomplete results once, with no retry after timeout. Each attempt reserves its worst-case price against a single run total. Reported usage settles the reservation, a provider preflight denial releases it, and missing usage or an interrupted attempt retains it. A cap stop prints the report for the cases reached.

The `--t0032` command fixes the model pair and cap. It uses the original 20 New Orleans cases and the exact 10 named and 10 blank trips from T0031. Both models run New Orleans before the named and blank groups, with Luna's added groups first. The report gives criteria 1–3 verdicts for Luna, both injection cases for criterion 4, each valid option's summary and computed status for #127, case latency percentiles, retry and failure counts, and costs. Live acceptance remains for Claude. [T0031 cases](../T0031-destination-options/06-rerun-script.md) · [Issue #127](https://github.com/phuc-minu/Khondi/issues/127)

## Commands and results

The regression test against the original runner:

```text
$ python -m uv run --frozen pytest -q --no-cov tests/test_estimate_comparison.py::test_comparison_rejects_wrong_destination
FAILED tests/test_estimate_comparison.py::test_comparison_rejects_wrong_destination
1 failed in 27.52s
```

From `backend` on the implementation commit, with fake providers and mock SDK transports:

```text
$ python -m uv run --frozen ruff check --no-cache .
All checks passed!
$ python -m uv run --frozen ruff format --check --no-cache .
59 files already formatted
$ python -m uv run --frozen mypy --strict .
Success: no issues found in 59 source files
$ python -m uv run --frozen pytest -q --no-cov --tb=short tests/test_estimate_comparison.py
..........................                                               [100%]
26 passed in 9.09s
```

The full backend suite ran in a local Linux container with isolated PostgreSQL 16 and Redis 7.4. Coverage warned about Windows paths for some mounted test sources. The test run and coverage gate finished successfully.

```text
$ uv run --frozen --no-sync python -m pytest -q --tb=short --cov --cov-fail-under=85
Required test coverage of 85% reached. Total coverage: 97.46%
337 passed, 9 deselected, 30 warnings in 121.63s (0:02:01)
```

GitHub CI and Claude review are pending.

## Approved live command for Claude

After the runner merges, run from the repository root on the owner's local stack. Compose supplies existing configuration to the one-off container. Enter each available model's current input and output rates in USD per million tokens from the official pricing pages when prompted. Keep the output and record it as the next numbered comparison report in this task folder. [OpenAI pricing](https://developers.openai.com/api/docs/pricing) · [Anthropic pricing](https://platform.claude.com/docs/en/about-claude/pricing)

```sh
docker compose run --build --rm --no-deps -T -e ESTIMATE_PROVIDER=fixture api \
  python -m evals.estimate_comparison --t0032 > /tmp/t0032-comparison-report.md
```

The runner instantiates the live adapters directly with fixed low effort and operator-entered rates. Production serves a configured model and uses per-account quotas and a persistent spend ledger. The CLI runs a serial comparison with its own in-memory cap. Its cost bound depends on the configured token ceilings and the entered rates covering the vendor's charges. For summary review, the report defines near as within 5% inclusive. Production calculates an exact under/on/over status. A cap stop can leave either model's results incomplete. Preserve the partial report for review.

## Quality review

Q2 exception. The implementation diff adds the committed trips, the required report and end-to-end fake-provider regression coverage. Production changes are limited to sharing the existing validation and deadline. No dependencies were added. R3 retry timing and #127 prompt or schema work are outside this handoff.
