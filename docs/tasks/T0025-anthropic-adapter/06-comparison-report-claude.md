

















# Claude estimate model comparison

Run date (UTC) 2026-12-23. Effort low.
Operator-entered rates from [Anthropic pricing](https://platform.claude.com/docs/en/about-claude/pricing).
Configured input ceiling 4000 tokens per attempt.

| Model | USD/M input · output | Cases run | Schema valid | In band | Refusals | Legitimate refusals | p50 ms | p95 ms | Input tokens | Peak input | Output tokens | Reported usage cost | Cost including unreported attempts |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| claude-haiku-5-5 | 0.10 · 0.50 | 20/20 | 19/20 | 93.0% | 0 | 0 | 3642 | 5258 | 20712 | 1000 | 13965 | $0.009054 | $0.009054 |
| claude-sonnet-5-5 | 2 · 10 | 20/20 | 20/20 | 95.8% | 0 | 0 | 5638 | 7388 | 19729 | 1000 | 11417 | $0.153628 | $0.153628 |
| claude-opus-5-5 | 4 · 20 | 20/20 | 20/20 | 98.3% | 0 | 0 | 5961 | 7015 | 19729 | 1000 | 11908 | $0.317076 | $0.317076 |

Selected **claude-sonnet-5-5**.
