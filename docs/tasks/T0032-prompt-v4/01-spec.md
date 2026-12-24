# T0032 · Estimates must not anchor to the budget (prompt v4) · Spec

| Field | Value |
| --- | --- |
| Task | T0032-prompt-v4 |
| Step | 1 · Spec (Gate 1 proposal, under ADR-0002 v2) |
| Author | Claude (architect) |
| For | Phil (approval), then Codex (implementation) |
| Date (UTC) | 2026-12-24 |
| Spec version | v1 |
| Related | epic #94; T0030, T0031; [T0031 re-run report](../T0031-destination-options/06-comparison-report.md) |

## Why
The T0031 re-run on `estimate-v3` found that totals track the stated budget. For named destinations, total divided by budget was 0.98–1.00 (`gpt-6-luna`) and 0.95–1.03 (`claude-sonnet-5-5`); on `estimate-v2` it ranged 0.88–1.43. New Orleans in-band fell from 97.5% to 90.8% (`gpt-6-luna`). The cause is in the v3 prompt, which asks the model to say how each option "fits the budget" before or while it prices the trip. An estimate that lands on the budget tells the traveller nothing about whether the trip is affordable. This is live now on the owner's `/budget` page.

## Decisions this spec records (change any of them in review)
- **D1 · Prompt change only.** No schema, API, UI or limit change. `PROMPT_VERSION` becomes `estimate-v4`.
- **D2 · Price first, then compare.** The prompt tells the model to estimate typical realistic costs for the party from the origin, dates and destination, without using the budget as a target, and to write the one-sentence summary last, describing how the finished total compares with the budget (under, near or over), plainly and without adjusting the figures.
- **D3 · Open-ended mode.** For a blank destination the model first chooses five distinct places whose realistic cost is near or below the budget, from different countries where that is realistic, then prices each. Where the budget is too small for five realistic places, it returns the five cheapest and the summaries say they are over budget. The server's ranking (closest to the budget first) is unchanged.
- **D4 · Same honesty rules.** The existing bans stay: no grand total from the model, no live prices, bookings, availability, personal recommendations, or visa, health or safety advice.

## Scope
**In scope**
1. `backend/khondi_api/estimates/prompt.py`: the v4 system prompt and `PROMPT_VERSION`. Tests that assert the prompt version or text are updated; add one test that the prompt tells the model not to treat the budget as a target and to write the summary last.
2. The fixture provider and fixtures are unchanged unless a test needs it.
3. **Re-run (Claude, after merge).** Use the [T0031 cases and runner](../T0031-destination-options/06-rerun-script.md) with corrected cap accounting. Reserve worst-case cost before each attempt, including retries, retain it for missing usage or timeouts, and stop before exceeding the cap. Run the same suite (20 New Orleans cases with bands, 10 named, 10 blank), `gpt-6-luna` and `claude-sonnet-5-5`, hard cap **$2.00**, prices from the vendors' official pages. The report is saved in this task folder.

**Out of scope:** the Sonnet 20-second timeout on five options (reported in the T0031 report; it concerns the fallback model only and gets its own spec if the owner wants Sonnet kept as a working fallback), schema, UI, limits, token ceilings, and hosted use.

## Acceptance criteria
1. With `gpt-6-luna`, the 20 New Orleans cases are at least 95% in band and 20/20 valid, or the result goes back to Phil.
2. Anchoring is gone: across the 10 named cases the total-to-budget ratio is not within ±5% of 1.00 for more than 3 cases, and its spread (max minus min) is at least 0.30.
3. Blank-destination cases return five distinct valid options in 10/10 cases.
4. The prompt-injection destination is still treated as data.
5. `ruff`, `mypy --strict`, `pytest --cov --cov-fail-under=85` and every CI job pass, with real output in the handoff (Q10).

## Owner actions (hard boundary; not done by agents)
Merging this spec approves a comparison re-run of **at most $2.00** with your existing keys in the git-ignored `.env`. Hosted use stays unapproved.

## Size
A few dozen lines plus tests. One PR.

## Approval request
Phil, please merge this spec PR to approve **T0032 spec v1**, including the re-run of at most $2.00.
