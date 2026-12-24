# T0030 · Illustrative breakdown and any destination · Spec

| Field | Value |
| --- | --- |
| Task | T0030-estimate-breakdown |
| Step | 1 · Spec (Gate 1 proposal, under ADR-0002 v2) |
| Author | Claude (architect) |
| For | Phil (approval), then Codex (implementation) |
| Date (UTC) | 2026-12-23 |
| Spec version | v1 |
| Related | epic #94; T0021 (port, prompt v1), T0022 (API), T0024 (`/budget`), T0029 (live model); T0031 follows this task |

## Why
Owner feedback after trying `/budget` live (2026-12-23):
1. The **basis** of each cost line is one short sentence. It needs more explanation and an illustrative breakdown.
2. The **destination** is fixed to New Orleans. It should be anywhere.

This task does both. Item 3 of the same feedback (five destination options) is T0031 and depends on this task.

## Decisions this spec records (change any of them in review)
- **D1 · Breakdown, not just a longer sentence.** Each category gets a short explanation plus a list of illustrative items whose amounts add up to the category amount (for example, Flights: 2 round-trip economy seats at about $450 each). Items are explanations of the number, not quotes: the page keeps its label *"AI estimate. Not a quote, a booking or a live price."* and each breakdown is headed "Illustrative breakdown".
- **D2 · Destination is free text.** One place name, 2–80 characters (a city, region or country), replaces the fixed New Orleans value. The origin stays a U.S. city or airport, so flights are priced from there. Currency stays USD.
- **D3 · One call, as before.** The breakdown comes back in the same response. No second request, no extra daily-limit use, no change to the spend reservation rules.
- **D4 · Bigger output, same money cap.** The breakdown needs more output tokens than the current 2,000. Codex measures real output and proposes a new `ESTIMATE_MAX_OUTPUT_TOKENS` (at most 6,000). The $20 monthly cap and the 20-per-day limit do not change. If the larger reservation would let fewer requests fit under the cap, the handoff says so.

## Scope
**In scope**
1. **Schemas** (`estimates/schemas.py`, `service.py`, `frontend/src/lib/budget-estimate.ts`, the contract fixtures and tests):
   - `EstimateInput.destination`: a trimmed string, 2–80 characters, replacing the `new-orleans` literal. The frontend schema and the API contract change together.
   - Each line gains `explanation` (up to 400 characters) and `breakdown`: 1–6 items of `{label, amount_usd}` (label up to 80 characters). The service checks that the items add up to the line amount to the cent and rejects the output otherwise, exactly as it rejects a missing category today. `basis` stays for compatibility and is shown as the one-line summary.
   - The grand total is still computed by the server, never by the model.
2. **Prompt** `estimate-v2` (bump `PROMPT_VERSION`): drop "New Orleans", treat the destination as data like every other field, require the explanation and the breakdown, state that figures are typical ranges and not live prices, and keep the existing refusals ("never provide a grand total, live prices, bookings, availability").
3. **Adapters.** Both adapters keep working with the new schema. The structured-output schema is regenerated from the model. The input ceiling check uses the new, longer prompt; the 1,024-token framing allowance is re-measured and recorded.
4. **Fixture provider** returns a deterministic breakdown for any destination so CI stays free of keys.
5. **`/budget` page.** The destination becomes a text field (label "Destination", hint "A city, region or country"). Each category row expands, keyboard-reachable, to show the explanation and the breakdown. The collapsed row still shows the one-line summary. All existing states, labels and focus behaviour are kept, at 320 and 390 px.
6. **Comparison re-run (Claude, after merge).** Because the prompt and schema change, Claude re-runs the comparison script for `gpt-6-luna` and the fallback `claude-sonnet-5-5` on the 20 New Orleans cases (plausibility bands unchanged) plus about 10 new cases in other destinations, checked for validity, breakdown reconciliation and a broad sanity range (no band is claimed for other destinations). Hard cap **$2.00** for the run, prices from the vendors' official pages. The report is saved in this task folder.

**Out of scope:** five destination options and the destination picker (T0031), live prices, bookings, maps, visas or safety advice, non-USD currency, non-U.S. origins, changing the daily limit or monthly cap, and any hosted use.

## Acceptance criteria
1. Any destination of 2–80 characters is accepted; one of 1 character or over 80 is rejected with a field error. Prompt-like text in a destination is handled as data and never changes the output rules (a test).
2. Every line in a valid response has an explanation and a breakdown that adds up to the line amount; a response where it does not is rejected as an incomplete estimate, with no estimate shown.
3. `/budget` shows the breakdown for each category with keyboard and screen-reader access, the AI-estimate label, and no horizontal scroll at 320 px; axe passes.
4. The fixture-provider and mock-transport tests cover both adapters with the new schema. No key and no network in CI. Peak input and output tokens are measured and the new output cap is justified in the handoff.
5. `ruff`, `mypy --strict`, `pytest --cov --cov-fail-under=85`, the frontend checks and every CI job pass, with real output in the handoff (Q10).
6. After merge, the re-run in Scope 6 stays under $2.00 and `gpt-6-luna` is 100% valid with the New Orleans cases at least 95% in band, or the result is reported and the model choice goes back to Phil.

## Owner actions (hard boundary; not done by agents)
Merging this spec approves a comparison re-run of **at most $2.00** with your existing keys in the git-ignored `.env`. Nothing else changes for you. Hosted use stays unapproved.

## Size
About 250–400 lines of non-test code plus tests and fixtures. One PR. Codex says so if it is larger.

## Approval request
Phil, please merge this spec PR to approve **T0030 spec v1** and **T0031 spec v1** together. Codex does T0030 first and starts T0031 only after T0030 merges.
