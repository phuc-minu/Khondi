# T0032 · Comparison runner · Claude review and QA, round 1

| Field | Value |
| --- | --- |
| Task | T0032-prompt-v4 (scope 3, #135 R4) |
| Step | 7 · Review and QA |
| Author | Claude (did not write this code) |
| For | Claude merge gate |
| Date (UTC) | 2026-12-29 17:54 |
| PR | #157 |
| Reviewed head SHA | ee7c642c1397f7babd479667a26d9a589b3c6b57 |
| Verdict | APPROVE_FOR_MERGE |

The branch was updated from `main` with no conflicts before this review. Product review was skipped because nothing travellers see changes.

## What was checked
- **Production change.** `service.py` moves the existing option checks into `validated_options` and names the 20-second limit. The order and conditions are the same, so behaviour is unchanged.
- **Retries.** They follow `generate()`: once for invalid, incomplete or retryable results, never after a timeout.
- **Cost cap.** The worst case is reserved before every attempt. It is replaced only by reported usage, or released when nothing was sent. The T0032 command has a fixed $2.00 cap and no option to raise it.
- **Report.** It covers criteria 1–4 and lists each summary beside its computed status for #127.

## Evidence
- 98 tests passed locally in the comparison, provider, OpenAI and estimate test files that exist. Ruff check and format passed.
- Three deliberate faults were each caught: no retry after a transient failure (4 tests failed), a cap check that ignores the next attempt (4), and accepting the wrong number of options (1).
- 300 simulated runs with random prices, usage and failures: true spend never exceeded the runner's own total, that total never exceeded $2.00, and no case had more than two attempts. The highest true spend was $1.86.
- The 10 named and 10 blank cases equal the T0031 script exactly, compared by program.
- All nine required checks passed on this SHA in [run 52577742611](https://github.com/phuc-minu/Khondi/actions/runs/52577742611).
- No live or paid call was made.

## Findings
None blocking. Note for the live run: the cap relies on the prices entered. The operator must enter the highest rate that can apply, including any cache-write rate.
