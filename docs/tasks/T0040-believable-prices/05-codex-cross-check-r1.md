# T0040 · Believable list prices · Codex cross-check, round 1

| Field | Value |
| --- | --- |
| Task | T0040-believable-prices |
| Step | 5 · Cross-check of the Claude-authored rework |
| Author | Codex (GPT-6.2-Sol); recorded by the reviewing Claude session from its report |
| Date (UTC) | 2026-12-30 |
| PR | #167 |
| Range reviewed | `6192ba9f344134fe744f9d2ae779f1113964bfe2..1857f85fb353829181dd1495cdb49b3f5c5bfa4a` |
| Verdict | `PASS` |

Codex wrote the implementation up to `6192ba9`. Claude wrote only this range, so merge-policy item 5 applies to it.

## Findings

| ID | Blocking | Finding | Outcome |
| --- | --- | --- | --- |
| T0040-X1 | no | The new row pattern rejects "Local transport" but would also accept a longer label such as "Ground transportation". The rework record overstates this as enforcing the full label. | Follow-up #168 |

Codex confirmed the cause from the CI log, that B2 requires the new label, that all six categories match exactly one row, that no assertion was dropped, and that no other test expects the old label. It did not rerun the signed-in browser test or the local lint, type and unit checks; CI covers those.
