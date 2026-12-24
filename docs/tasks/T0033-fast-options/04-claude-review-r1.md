# T0033 · Anywhere in under five seconds · Claude review and QA · round 1

| Field | Value |
| --- | --- |
| Task | T0033-fast-options |
| Step | 4 · Code review and QA, round 1 (first slice: list and detail contract) |
| Author | Claude (code reviewer and senior QA; did not write the code) |
| For | The merging Claude |
| Date (UTC) | 2026-12-24 14:22 |
| PR | #129 |
| Commit reviewed | 12e18da149ac7c668c9174883c01f3af3793350a (`b5270e8` implementation + `12e18da` handoff) |
| Responds to | `03-codex-handoff.md` |
| Verdict | Code review `APPROVE_FOR_MERGE`; QA `BLOCKED` (`e2e` and `stack` had not finished) |

## Summary
The contract slice is correct and nothing in the app calls it yet, so API and UI behaviour are unchanged. No blocking finding. The PR cannot merge yet: `e2e` and `stack` were still running when this was written, so QA is not passed.

## Findings
| ID | Severity | Rule | File:line | Problem | Required fix |
| --- | --- | --- | --- | --- | --- |
| R1 | non-blocking (medium) | Q10 | `02-approval.md`, last paragraph | It says Claude reviewed state lifetime, replay protection, concurrency, cost and QA before implementation. I found no record of that: no review file in this task folder, no review on #125 (only the Codex bot summary comment). Treat the statement as unverified. This file records the correction, since handoff files are append-only. | Spec "Evidence and approval" asks for that architecture and QA review. Record it before the next slice (state, accounting, routes) is implemented. This slice has none of those. |
| R2 | non-blocking | Q5 | `anywhere.py` `AnywhereList.from_estimate` | Only the tests call it. | Use it from the fixture provider in the next slice, or move it into the tests. |
| R3 | non-blocking (integration) | Q6, Q7 | `anywhere.py` `CategoryAmounts.total`, `AnywhereList.report` | The 10 × budget category limit is enforced at `report()`, not at parse time, and raises a plain `ValueError`. A list that parses can still be rejected. | The service must treat it as `invalid_output` (retry, then `estimate_incomplete`, as `service.py` does) and save report state only after `report()` succeeds. |
| R4 | non-blocking (integration) | spec 3 | `anywhere.py` `AnywhereCard` | T0031 D4 puts the "check official sources" notice in each option's `not_included` list. Compact cards have no such list; they carry only the AI-estimate label. | The web slice must show the travel disclaimer on the list itself. |
| R5 | note | Q10 | `03-codex-handoff.md` | The handoff reports 90.09% coverage without integration services. I got the same 171 passed and 52 deselected, but 76.50% coverage. CI reports 94.02% with the services. | None. CI is the authority. |

## Code review
- Scope matches spec v1 item 1's contract part; no route, provider, storage, web, dependency or CI change (Q1–Q3, Q12, Q16).
- The provider list takes only destination, six strict integer cent amounts and one reason; the server computes total, difference and status. Amounts come before reason in the JSON schema.
- `option_index` keeps the provider-list position after sorting, so server state must hold the original `AnywhereList`, the budget and the trip. `DetailSelection` accepts no client price.
- `check_detail` compares the destination and each category, not only the total. It assumes a validated `ProviderOption`, which already enforces the six categories and item sums.
- No logging, secrets or personal data (Q14, Q15). Nothing on the hard boundary. No closing keyword in the PR body.

## QA results
From `backend`, `UV_PROJECT_ENVIRONMENT` in a temporary folder, `ENVIRONMENT=ci`, CI `DATABASE_URL` and `REDIS_URL`. Docker was not running here.

| Suite | Command | Status | Evidence |
| --- | --- | --- | --- |
| Lint, format, types | `ruff check .`, `ruff format --check .`, `mypy --strict .` | PASS (local) | "All checks passed!", "50 files already formatted", "Success: no issues found in 50 source files" |
| New contract tests | `pytest --no-cov tests/test_anywhere.py` | PASS (local) | 9 passed |
| Backend, services absent | `pytest -m "not integration and not stack" --cov` | tests PASS, coverage gate not met locally | 171 passed, 52 deselected, 76.50% (see R5) |
| Diff hygiene | `python scripts/check_diff_hygiene.py origin/main` | PASS (local) | "Diff hygiene: no violations." |
| Extra probes (not committed) | script against the public models | PASS | see below |
| Backend, full as in CI | `backend` job | PASS (CI) | 214 passed, 9 deselected, coverage 94.02%, `anywhere` tests 9/9 |
| Frontend | `frontend` job | PASS (CI) | 116 passed in 12 files; no frontend file changed |
| `detect`, `diff-hygiene`, `repo-tooling`, `secret-scan`, `images` | CI | PASS (CI) | all `success` |
| `e2e`, `stack` | CI | NOT RUN to completion | in progress when written; [run 51602911537](https://github.com/phuc-minu/Khondi/actions/runs/51602911537) |
| Live latency, replay evals | | NOT RUN | paid; needs its own budget, and no route uses the contract yet |

Probes: rejected integral floats, field-name keys, extra or null amounts, extra client fields, missing currency, blank or over-long reason, NFKC duplicate destination, truncated and non-object JSON, a category one cent over 10 × budget, and all 20 cross-wired detail pairs. Totals, differences, statuses and order matched the existing service for budgets of $3,000, $3,200 and $100,000. The fixture list is 1,164 bytes. All-zero amounts are accepted, as the existing contract also allows.

## Merge gate items
- [x] Reviewer session did not write this code
- [x] Not a UI change; no designer review needed
- [x] Nothing on the hard boundary
- [x] PR body uses `Refs #94` with no `Closes`/`Fixes`/`Resolves`
- [ ] Every required check green: `e2e` and `stack` outstanding
- [ ] QA pass recorded
- [ ] R1–R4 linked as follow-up issues (merge gate item 7)

## Acceptance criteria coverage
| # | Criterion | Verified how | Result |
| --- | --- | --- | --- |
| 1 | Five actionable cards timed from submit | no route or UI yet | open |
| 2 | Ten cases under 5,000 ms | needs integration and a paid budget | open |
| 3 | Card content, closest first, honest overages | contract tests and probes; UI and disclaimers open (R4) | partly covered |
| 4 | Detail load measured, reopen immediate | no detail route yet | open |

## Next step
When `e2e` and `stack` finish, record the QA result in the next numbered file. This file and the INDEX row are evidence-only, so the review verdict on `12e18da` carries over; prove it with the two `git diff` commands in the merge policy, and require all checks green on the final head. File the follow-ups, then write the merge record. Keep #94 open: T0033 is not complete.
