# Estimate model comparison

Run date (UTC) 2026-12-23. Effort low.
Operator-entered rates from [openai pricing](https://developers.openai.com/api/docs/pricing).
Configured input ceiling 4000 tokens per attempt.

| Vendor | Model | USD/M input · output | Cases run | Schema valid | In band | Refusals | Legitimate refusals | p50 ms | p95 ms | Input tokens | Peak input | Output tokens | Reported usage cost | Cost including unreported attempts |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| openai | gpt-6-luna | 0.10 · 0.50 | 20/20 | 20/20 | 95.8% | 0 | 0 | 3807 | 4774 | 6075 | 310 | 8629 | $0.004922 | $0.004922 |
| openai | gpt-6.2-sol | 2 · 10 | 20/20 | 20/20 | 88.3% | 0 | 0 | 5548 | 6561 | 8135 | 413 | 6953 | $0.085800 | $0.085800 |
| openai | gpt-6.3-astra | 8 · 40 | 20/20 | 20/20 | 89.2% | 0 | 0 | 10765 | 13611 | 6075 | 310 | 7596 | $0.352440 | $0.352440 |

Selected **openai / gpt-6-luna**.
