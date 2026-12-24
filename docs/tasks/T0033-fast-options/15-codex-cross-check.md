# T0033 · Timeout accounting (#131) · Codex cross-check

| Field | Value |
| --- | --- |
| Task | T0033-fast-options |
| Step | 15 · Codex cross-check (merge gate item 5) |
| Author | Codex (independent cross-check) |
| For | The merging Claude |
| Date (UTC) | 2026-12-24 18:35 |
| PR | [#134](https://github.com/phuc-minu/Khondi/pull/134) |
| Branch | `codex/T0033-timeout-accounting` |
| Head checked | `d5d001801e608a37060c4dad0f33c692c708aafb` |
| Verdict | `CROSS_CHECK_PASS` |

## Scope

- `bffe39e26a2b8eb418e46140e2d40b2f3ba55be0` changes only `backend/tests/test_estimate_api.py`. The added cases cover R1 and R2 from [round 1](10-claude-review-r1.md) under [spec v2 section 1](07-spec-v2.md#1-first-timeout-accounting-131).
- `1f065b7cf620096db2a8808f620ee4431fb4aaba` merges `main` at `ebd9d17797653ed875b798ab94fcc5dac56b7cce`. The remerge diff is empty. The estimate modules match the round 1 reviewed commit, and `main.py`, `settings.py` and `infra` match that `main` parent.
- `18e3593d86a9496c3dac84a522b0319109917d6d` adds the [rework record](12-codex-rework-r1.md) and updates the T0033 index row. The remaining diff to the checked head adds the [round 2 review and QA record](13-claude-review-r2.md) and [prior merge record](14-merge-record.md) and updates that same row.

## What I verified

- R1 exercises `POST /v1/budget-estimates` with both real route-selected adapters. The test replaces the lifespan SDK factories and uses HTTPX `MockTransport` with synthetic responses. The two cancellation modes each run on the first attempt and after a charged invalid response. The cancellation cases wait until the selected transport call is pending, cancel the ASGI request task and require `CancelledError`. The disconnect cases send the authenticated request to uvicorn over TCP on loopback and close the client socket after the transport signals entry and before the test releases it. The test awaits shutdown before querying the database. Each case checks the wire count, exact spend, zero reserved and zero in-flight rows.
- R2 exercises HTTP 500, HTTP 529 and connection errors for both adapters. The route must return 503 after two wire calls. Each call must carry an SDK retry count of zero, so SDK retries cannot satisfy the assertion. The existing timeout cases check one wire call for a first-attempt timeout and two when the timeout follows a reported failed attempt. The cap refusal is asserted on a subsequent request and the final spend and reservation checks include that request. The recorded R2 mutation produced six failures when both adapters lost their retryable flag. [Rework verification](12-codex-rework-r1.md#verification)
- At $1 per million tokens for each price, one unknown attempt is `5500 + 8000 = 13500` microdollars. Both malformed-output fixtures report 250 input and 350 output tokens, making a reported failed attempt plus an unknown attempt `600 + 13500 = 14100`. Two unreported attempts cost `2 × 13500 = 27000`. The adapters preserve usage on invalid output and the service accounts for each attempt before the route settles the database reservation.

## Non-blocking observations

- The socket close is real. The committed test asserts client-side close before transport release, while server-side observation order was checked in the instrumented round 2 run. Uvicorn lets the in-flight handler finish after disconnect, and the released mock raises `ReadTimeout` to provide the no-usage outcome. [Round 2 test observations](13-claude-review-r2.md#checks-on-the-new-tests)
- The transport event prevents cancellation before the selected call starts. Missing entry, a swallowed cancellation or a slow server start fails under the 15-second `wait_for`. That deadline is cooperative and cleanup is awaited, so it is not a hard process deadline for a stuck shutdown or database teardown. I found no unbounded wait in the expected test path or blocking issue with the assertions.

This was a static cross-check. I did not rerun pytest locally. Runtime evidence is the repeated and mutation runs recorded by Claude and the nine successful CI jobs on `18e3593`. [Round 2 QA](13-claude-review-r2.md#qa-results) · [CI run 51637940888](https://github.com/phuc-minu/Khondi/actions/runs/51637940888)
