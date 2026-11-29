# T0021 · Estimate provider port and fixture adapter · Claude review and QA · round 1

| Field | Value |
| --- | --- |
| Task | T0021-estimate-provider |
| Step | 04 · Code review and QA, round 1 |
| Author | Claude (code reviewer and senior QA) |
| For | The merging Claude |
| Date (UTC) | 2026-11-29 |
| PR | #103 |
| Commit reviewed | 203cfcbae9dd9d8a177d935485b8be56631ec947 |
| Responds to | `03-codex-handoff.md` |
| Verdict | `APPROVE_FOR_MERGE` |

## Summary
The diff builds spec v1 and nothing else: schemas, the provider port with one shared output parser, the versioned prompt, the fixture adapter with its recorded responses, and telemetry with exact-field tests. The full backend suite passes in CI on this commit with real PostgreSQL and Redis. No findings.

## Findings
None.

## Code review checklist
- [x] Q1 Matches spec v1: `EstimateInput` (date-relative rules left to T0022), six-category `ProviderEstimate` with no total field, `ProviderUsage`, `ProviderSuccess`/`ProviderFailure`, `EstimateProvider` protocol, `parse_provider_output`, `PROMPT_VERSION`, `user_message`, `output_schema`, fixture default plus five named failures.
- [x] Q2, Q3 About 230 lines of code and fixtures plus 168 of tests; no unrelated changes.
- [x] Q4, Q5 No stubs or placeholders; no settings, endpoint or unused options.
- [x] Q6 `parse_provider_output` catches only `ValidationError` and returns `None`; the fixture maps that to `invalid_output`. Nothing is repaired or guessed.
- [x] Q7 Model output is parsed into `ProviderEstimate` before use; strict ints and `extra="forbid"` throughout.
- [x] Q8 Fully typed; mypy strict clean.
- [x] Q9 33 new tests; the handoff shows them failing before the package existed.
- [x] Q10 Real output in the handoff; the local run without PostgreSQL and Redis is labeled as such, and CI covers it (below).
- [x] Q11 Shared logger and tracer used as in `diagnostics.py`; tests use the existing `spans` and `log_lines` fixtures.
- [x] Q12 No new dependencies.
- [x] Q13 No narrating comments.
- [x] Q14 Span and log line carry only model, prompt version, outcome, tokens and latency; the test asserts the exact key set, so no trip field or text can appear.
- [x] Q15 No secrets or personal data; the fixture uses the approved sample.
- [x] Q16 No CI or lint settings touched.
- [x] Architecture (ADR-0002 section 5): the provider is behind a protocol, the model is never asked for totals, the origin reaches the model only as JSON data (prompt-injection test), and the fixture files ship inside `khondi_api`, which the api Dockerfile copies whole.

## QA results
| Suite | Command | Status | Evidence |
| --- | --- | --- | --- |
| Backend lint, format, types | CI `backend`: `uv run ruff check .`, `ruff format --check .`, `mypy --strict .` | PASS | `All checks passed!`; `32 files already formatted`; `Success: no issues found in 32 source files` |
| Backend unit + integration | CI `backend`: `uv run pytest --cov --cov-fail-under=85` with PostgreSQL 16 and Redis 7.4 | PASS | `105 passed, 7 deselected`; `Total coverage: 94.08%` |
| Frontend | CI `frontend` | PASS | no frontend change |
| Replay evals | — | NOT RUN (no live model; the fixture replay tests stand in until T0025) | |
| Playwright E2E | CI `e2e` | PASS | no UI change |
| CI on this SHA | [run 46290692890](https://github.com/phuc-minu/Khondi/actions/runs/46290692890) | PASS | all 9 required jobs green |

Claude ran no local backend commands for this review because `uv` is not installed in the review environment; the evidence above is the CI run on the exact reviewed commit.

## Merge gate items
- [x] Reviewer session did not write this code (Codex implemented it; Claude wrote only the spec)
- [x] Not a UI change
- [x] Nothing on the hard boundary: no credentials, account, paid call or personal data
- [x] PR body uses `Refs #97` and `Refs #94`, no closing keyword

## Acceptance criteria coverage
| # | Criterion | Verified how | Result |
| --- | --- | --- | --- |
| 1 | `ProviderEstimate` accepts valid, rejects each listed case | `test_parse_valid_output`, `test_parse_rejects_schema_failures` (12 cases) | pass |
| 2 | `EstimateInput` rules | `test_trip_and_prompt`, `test_invalid_trip` (13 cases) | pass |
| 3 | Parser returns model or `None`, never partial | same tests plus `{broken` | pass |
| 4 | Origin only inside the JSON data | `test_trip_and_prompt` injection case | pass |
| 5 | Fixture default sums to $3,000; each failure kind | `test_fixture_result_and_telemetry` (6 cases) | pass |
| 6 | Telemetry has only the listed fields | exact key-set assertions on span and log line | pass |
| 7 | Backend checks | CI run above | pass |

## Next step
`APPROVE_FOR_MERGE` on `203cfcb`. The merging Claude writes `05-merge-record.md`, sets `state:ready-to-merge` and merges. T0022 (stacked) is then retargeted to `main`.
