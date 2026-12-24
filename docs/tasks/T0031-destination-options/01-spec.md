# T0031 · Five destination options · Spec

| Field | Value |
| --- | --- |
| Task | T0031-destination-options |
| Step | 1 · Spec (Gate 1 proposal, under ADR-0002 v2) |
| Author | Claude (architect) |
| For | Phil (approval), then Codex (implementation, after T0030 merges) |
| Date (UTC) | 2026-12-23 |
| Spec version | v1 |
| Related | epic #94; depends on [T0030](../T0030-estimate-breakdown/01-spec.md) (breakdown and free-text destination) |

## Why
Owner feedback (2026-12-23): the first report should list **five optional destinations** for the budget, and each should open an illustrative breakdown.

## Decisions this spec records (change any of them in review)
- **D1 · Destination is optional.** Leave it blank, or choose "Anywhere", and the report shows five options. Name a place and the report is the single estimate from T0030, with no alternatives. The default is five options.
- **D2 · One call returns all five, each with its full breakdown.** Opening an option is client-side; it makes no request and costs nothing. One request is one estimate for the daily limit and the spend reservation. The reservation is scaled to the larger output (Codex proposes the output cap from measurement, at most 8,000 tokens, and says what it does to how many requests fit under the $20 cap).
- **D3 · What an option is.** Destination name, a one-sentence reason it fits the budget, the server-computed total and its difference from the budget, and the T0030 breakdown. Options are sorted by total, the one closest to the budget first. The five should differ: not five cities in one country unless the budget demands it.
- **D4 · Same honesty rules.** Every option carries the AI-estimate label. The model must not claim live prices, availability, or that a place is open, safe or recommended for the traveller. No visa, health or safety advice; the page says to check official sources, in the "not included" list.

## Scope
**In scope**
1. **Contract.** The response becomes `{estimate_id, currency, budget_cents, options: [...]}` with 1 option for a named destination and 5 for "Anywhere"; each option is the T0030 estimate plus `destination` and `summary`. The `/budget` frontend schema, the contract fixtures and the error contract move together. The server checks the count (exactly 5 or 1), that each option reconciles as in T0030, and rejects a duplicated destination.
2. **Prompt** `estimate-v3`: an "options" variant for the blank destination, with the instructions in D3 and D4. The model never sets totals.
3. **Fixture provider** returns five deterministic options.
4. **`/budget` page.** The destination field becomes optional with the hint "Leave blank for five ideas". The report lists the five options as cards, keyboard-reachable, each showing destination, summary and total versus budget. Choosing one opens its breakdown with a way back to the list, focus moving sensibly both ways. A named destination skips the list. All states, labels and the 320 and 390 px layouts stay accessible; axe passes.
5. **Comparison re-run (Claude, after merge).** `gpt-6-luna` and `claude-sonnet-5-5` on about 10 blank-destination cases plus the T0030 cases, checking validity, five distinct destinations, reconciliation and a broad sanity range. Hard cap **$2.00**; the report is saved in this task folder.
6. **E2E.** Extend the T0026 suite: blank destination shows five options; a named one shows one; opening and returning keeps the trip; a denied request still makes no provider call.

**Out of scope:** live prices, bookings, maps, saving or comparing options, filters (region, month, trip style), visas or safety advice, non-U.S. origins, changing limits or caps, hosted use.

## Acceptance criteria
1. Blank or "Anywhere" returns five distinct options that each reconcile; a named destination returns one. Anything else (zero, two, six, duplicates) is rejected as an incomplete estimate.
2. One request uses one daily-limit unit and one reservation; the reservation covers the measured worst-case output.
3. `/budget` meets the keyboard, focus, label and layout requirements in Scope 4, and axe passes.
4. No key and no network in CI. `ruff`, `mypy --strict`, `pytest --cov --cov-fail-under=85`, the frontend checks and every CI job pass, with real output in the handoff (Q10).
5. After merge, the re-run stays under $2.00 and reports validity and distinctness per model, or the result goes back to Phil.

## Owner actions (hard boundary; not done by agents)
Merging this spec approves a comparison re-run of **at most $2.00** with your existing keys in `.env`. Hosted use stays unapproved.

## Size
About 300–450 lines of non-test code plus tests. One PR. Codex says so if it is larger.

## Approval request
Merging the combined spec PR approves **T0031 spec v1**. Codex starts it only after T0030 has merged.
