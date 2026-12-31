# T0043 · Mix nearby and farther places · Second comparison: failed, stopped

| Field | Value |
| --- | --- |
| Task | T0043-near-and-far |
| Step | 8 · Claude review, paid comparison and close-out |
| Author | Claude (wrote none of this code) |
| Date (UTC) | 2026-12-31 18:10 (run), 18:11 (report) |
| PR | #184, closed without merging |
| Commit tested | `5675eb65333577ae5ddcea5695175ee4957b74a3` |
| Responds to | [07-codex-handoff.md](07-codex-handoff.md) |
| Issues | Refs #170 |
| Result | **Failed.** Under [spec v2](05-spec-v2.md) the current instruction stays and there is no third attempt |

## Result
36 searches, run once with `gpt-6-luna`. Cost **$0.005778** of the $0.11 cap. The speed check was not needed. Three lists per trip and version.

| Trip | Current | New | Rule | Passed |
| --- | --- | --- | --- | --- |
| Chicago | 0 of 3 with a mix | 1 of 3 | at least 2 | **no** |
| New York | 1 of 3 with a mix | 2 of 3 | at least 2 | yes |
| Chicago and New York together | 1 | 3 | more than current | yes |
| Anchorage | 3 of 3 lists returned | **0 of 3 returned** | five usable places | **no** |
| Houston | 3 of 3 lists with a place that fits | 2 of 3 | at least as many | **no** |
| Houston, middle "most expensive" total | $1,140 | $1,490 (31% higher) | at most 25% higher | **no** |
| Houston, dearest over-budget flight trip | dearest place $1,250 | $1,630 | not above $1,250 | **no** |
| Miami | all rules | all rules | | yes |
| Detroit | all rules | all rules | | yes |

Four new lists also offered a far place over budget, which the rules forbid: New York City from Chicago ($4,600), and Santa Fe twice and Denver from Houston ($1,400 to $1,630).

**Anchorage is the reason not to ship this.** Every new-instruction search from there listed Anchorage itself, was refused twice, and returned nothing. A traveller would have seen an error. The current instruction returned all three.

Every list that came back took 4.1 seconds or less, retries included.

## How it was judged
- I judged every list for near, far, mix and practicality with versions hidden, and saved that before opening the key. SHA-256 of the saved judgements starts `e0624434900baf58`.
- The scoring tool stopped with an error, as designed, because three searches had no list. It never counts missing lists as a pass. I ran its own `compare` on the five complete trips for the table above.
- One close call: a current Anchorage list priced Juneau with $0 flights although no road goes there. I counted it as a cost mix-up and not as a mix. Counting it either way does not change the result.
- Three lists per trip is a small sample. The Anchorage and Chicago failures do not depend on a close call.

## Review of #184
No blocking finding in the code. Ruff, format and `mypy --strict` passed. The 10 comparison and scoring tests passed, and 15 of 15 faults put in on purpose were caught. The first run's folder was unchanged after this run.

## What happens now
#184 is closed without merging, so blank searches keep `anywhere-list-v3`. The branch keeps the code and the tool. The raw results stay on the operator's computer.
