# T0039 · Honest budget answers · Live run

| Field | Value |
| --- | --- |
| Task | T0039-honest-budget |
| Step | 6 · Live run after merge |
| Author | Claude |
| For | Phil |
| Run (UTC) | 2026-12-30, 23:12, once, on the owner's local copy |
| Code | `main` at `c16a719`, `gpt-6-luna` |
| Approval | [Spec v1](01-spec.md), at most $0.05 |
| Cost | $0.000769 from the spend ledger. One attempt per call, no retries |

## Result
**The change works, and the run passes its written test: all three answers appeared, and every sentence or line matched its total. It also showed a separate pricing problem in the five-place list (#164).**

The trip was Detroit, 4 adults and 4 children, one night, $100.

| Call | Time | What the page showed | Matches its total |
| --- | ---: | --- | --- |
| New Orleans | 5.5 s | $3,460. "The estimated total is $3,360 over your $100 budget." | yes |
| Blank destination | 2.3 s | Five places: three at $80 and two at $100 | yes, all five |
| Breakdown of Ann Arbor | 3.7 s | $80. "The estimated total is $20 under your $100 budget." | yes |

Times run from the click to the server's answer, not to the finished page.

## The cause of #158 is confirmed
Flights to New Orleans came to $2,400. The old rule rejected any category above $1,000 for a $100 budget, so this answer would have been refused.

## The new problem
The five-place list priced a night away for eight at $80 to $100. The Ann Arbor breakdown had $80 of flights and $0 for lodging and food. Its reasons admitted the problem, for example "lodging would make this impractical." The page then correctly calculated "under budget" from prices that are not believable. This task did not change those prompts or prices. The old rule would not have caught it, because the amounts were too low, not too high. Every basis in the breakdown also read like "Supplied amount: 0 cents." Both are in #164. This was one search, so how often it happens is not known.

My script marked the list as failed, because it expected every place to be over budget. That expectation was not in the spec. The comparison above is against the spec.

## Page check
Screenshots at 1280 px and 390 px were captured for all three pages, with no sideways scrolling in any of them. I looked at the New Orleans estimate and the breakdown at 1280 px and the list at 390 px. The new sentence fits the existing layout, and the three card reasons that mention the budget are hidden.
