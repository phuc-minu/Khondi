# T0031 · Five destination options · Claude review and QA · round 1

| Field | Value |
| --- | --- |
| Task | T0031-destination-options |
| Step | 4 · Code review and QA, round 1 |
| Author | Claude (code reviewer and senior QA) |
| Date (UTC) | 2026-12-24 |
| PR | #122 |
| Commit reviewed | 80fa4dcfd539e26468c86885edf928d44213c29b (Codex's commits rebased onto `main` after #121 to clear an `INDEX.md` conflict) |
| Responds to | `03-codex-handoff.md` |
| Verdict | `APPROVE_FOR_MERGE` |

## Summary
Matches spec v1 Scope 1–4 and 6. A blank, omitted, null or "Anywhere" destination returns five distinct options; a named destination returns one, which must match the requested name. Totals and differences are computed by the server. Prompt `estimate-v3`; fixture provider returns five deterministic options.

## Findings
| ID | Severity | Rule | File | Problem | Fix |
| --- | --- | --- | --- | --- | --- |
| R1 | non-blocking | spec | `service.py` | The spec said both "sorted by total" and "closest to the budget first". Codex ranks by distance from the budget, lower total on ties, and recorded the reading. | Accepted; matches the owner's intent (best fit first). |
| R2 | non-blocking | cost | `settings.py` | New ceilings 5,500 input and 8,000 output tokens roughly double the worst-case reservation again; measured fixture output is far lower. The $20 cap and daily limit are unchanged. | Accepted. The owner's `.env` pins the older ceilings and must be updated after merge. |
| R3 | non-blocking | spec | comparison | Distinctness of places is checked by normalised name only; geographic diversity is a prompt instruction and is checked in the paid re-run, not in code. | Accepted. |

## Review
- Count rule: the service accepts exactly 5 options for an open destination and 1 for a named one, else it retries and then returns `502 estimate_incomplete`. The provider schema rejects zero, two, six and duplicate (NFKC, case-folded) destinations.
- Each option reconciles line by line as in T0030; one request is one daily unit and one reservation.
- Prompt safety: values stay data; the prompt now also forbids visa, health, safety advice and personal recommendations.
- UI: cards for five options, focus to the detail heading on open and back to the card on return, trip kept on edit, the AI-estimate label and the official-sources note.
- No key, no paid call, no new dependency. The T0026 `fixture_stack` deselection is intact.

## QA evidence
Quality gates run [51500169384](https://github.com/phuc-minu/Khondi/actions/runs/51500169384) on the reviewed SHA: all nine required checks passed, including `e2e` and `stack`. Codex's local run is in the handoff (204 backend tests, 97.01% coverage, 116 frontend tests). I did not re-run locally.

## Verdict
`APPROVE_FOR_MERGE`. Scope 5, the paid comparison re-run, follows (at most $2.00).
