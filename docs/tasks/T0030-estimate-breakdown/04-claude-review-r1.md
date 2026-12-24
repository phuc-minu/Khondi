# T0030 · Illustrative breakdown and any destination · Claude review and QA · round 1

| Field | Value |
| --- | --- |
| Task | T0030-estimate-breakdown |
| Step | 4 · Code review and QA, round 1 |
| Author | Claude (code reviewer and senior QA) |
| Date (UTC) | 2026-12-24 |
| PR | #120 |
| Commit reviewed | 9bc17f85b93cb1599914fb73e5f36fc3bd25a70c |
| Responds to | `03-codex-handoff.md` |
| Verdict | `APPROVE_FOR_MERGE` |

## Summary
Matches spec v1 Scope 1–5. Free-text destination, `estimate-v2` prompt, per-line explanation and breakdown that must reconcile to the cent (checked in the provider schema and again in the service), larger input and output ceilings, fixtures, and the `/budget` disclosure UI.

## Findings
| ID | Severity | Rule | File | Problem | Fix |
| --- | --- | --- | --- | --- | --- |
| R1 | non-blocking | spec | `backend/evals/estimate_comparison.py` | Scope 6 needs a .00 cap and non-New-Orleans cases; the script keeps its T0029 model list, bands and  cap. Codex flagged this and did not guess. | Claude supplies the Scope 6 runner and cases when running the re-run after merge. |
| R2 | non-blocking | cost | `ESTIMATE_MAX_OUTPUT_TOKENS` | New ceilings (4,600 in, 5,000 out) roughly double the worst-case reservation: about 3,378 full-cost requests per $20 on gpt-6-luna (was 7,142), 168 on claude-sonnet-5-5 (was 357). Measured fixture output is about 740 tokens, so real spend per request stays far below the reservation. | Accepted. The $20 cap and 20-per-day limit are unchanged. |

## Review
- Prompt data handling: the destination is a value in the user JSON and the system prompt says to treat it only as data. Output is schema-validated, so injected text cannot add categories or totals. The grand total is still computed by the server.
- Reconciliation: breakdown items must sum to the line amount in `ProviderLine` and again in `service.py`; a mismatch takes the existing invalid-output retry and `estimate_incomplete` path. Cents come from exact Decimals.
- Input bound: the fixed bound now includes the 1,024-token framing allowance and counts the compact JSON the SDKs send. Codex measured peak wire input of about 1.3k tokens against it.
- Logs: a regression assertion keeps the destination out of request logs. No keys, no paid call, no new dependency.
- UI: each category has a keyboard-operable disclosure with `aria-expanded` and `aria-controls`, the "Illustrative breakdown" heading and the unchanged AI-estimate label.

## QA evidence
Quality gates run [51493272851](https://github.com/phuc-minu/Khondi/actions/runs/51493272851) on the reviewed SHA: all nine required checks passed, including `e2e` (signed-in Playwright and axe) and `stack`. Codex's local run is in the handoff (189 backend tests, 96.90% coverage). I did not re-run locally.

## Verdict
`APPROVE_FOR_MERGE`. The paid comparison re-run (Scope 6) happens after merge and can send the model choice back to Phil.
