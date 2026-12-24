# T0022 · Estimate API · Test fix (time-dependent log check)

| Field | Value |
| --- | --- |
| Task | T0022-estimate-api |
| Step | 13 · Claude test fix after merge |
| Author | Claude |
| Date (UTC) | 2026-12-24 |
| PR | #119 |

`test_fixture_totals_and_telemetry` asserts that the trip's start date never appears in the request log. The start date was tomorrow in Chicago, which equals today's UTC date from 00:00 to about 06:00 UTC, so it matched the log timestamp. The check failed at 01:50 UTC on an unrelated docs PR (run 51485824733).

The test now starts its trip 10 days ahead (`DISTANT`), so the date cannot match a timestamp. Only the test changed. The assertion's meaning, that no trip date is logged, is unchanged.
