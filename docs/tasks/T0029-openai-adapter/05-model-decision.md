# T0029 · Live estimate model decision

| Field | Value |
| --- | --- |
| Decided by | Product Owner, 2026-12-23 ("use gpt-6-luna") |
| Recommended by | Claude |
| Reports | [Claude](../T0025-anthropic-adapter/06-comparison-report-claude.md), [OpenAI](04-comparison-report-openai.md), both run 2026-12-23, effort low, 20 fixed cases |

## Result
| Vendor | Model | USD/M in · out | Valid | In band | p50 ms | Run cost | Qualifies |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- |
| OpenAI | gpt-6-luna | 0.10 · 0.50 | 20/20 | 95.8% | 3807 | $0.0049 | yes |
| OpenAI | gpt-6.2-sol | 2 · 10 | 20/20 | 88.3% | 5548 | $0.0858 | no (band) |
| OpenAI | gpt-6.3-astra | 8 · 40 | 20/20 | 89.2% | 10765 | $0.3524 | no (band) |
| Claude | claude-haiku-5-5 | 0.10 · 0.50 | 19/20 | 93.0% | 3642 | $0.0091 | no (valid, band) |
| Claude | claude-sonnet-5-5 | 2 · 10 | 20/20 | 95.8% | 5638 | $0.1536 | yes |
| Claude | claude-opus-5-5 | 4 · 20 | 20/20 | 98.3% | 5961 | $0.3171 | yes |

Rule: cheapest candidate with 100% valid, no legitimate refusals and at least 95% of lines in band. Cheapest qualifier: **openai / gpt-6-luna**. Fallback: `claude-sonnet-5-5`. Total spend across both runs about $0.95 against the $5.00 cap per run.

## Decision
`ESTIMATE_PROVIDER=openai`, `ESTIMATE_MODEL=gpt-6-luna`, `ESTIMATE_PRICE_INPUT_PER_MTOK_USD=0.10`, `ESTIMATE_PRICE_OUTPUT_PER_MTOK_USD=0.50`. Set in the owner's local `.env`; no key is recorded here.

## N2: peak input against the bound
Fixed-case bound including the 1,024-token framing allowance: 2,627–2,686 tokens (T0029 handoff). Reported peak input: gpt-6-luna 310, claude 1,000. Both are inside the bound and the 4,000 ceiling, so N2 holds. The allowance stays provisional until real traffic is measured.

## Caveats
- Only 20 cases; luna clears the 95% bar narrowly. Re-measure after real use.
- Band is a plausibility measure against the approved $3,000 sample, not a quality ranking.
- OpenAI's pages do not name structured-output support for luna or sol; all runs were 20/20 valid regardless.
- Not yet verified live end to end through `/budget`; that is T0026.
