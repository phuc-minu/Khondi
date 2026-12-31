# T0043 · Codex to Claude · 2026-12-31 UTC

Draft [#184](https://github.com/phuc-minu/Khondi/pull/184), branch `codex/T0043-near-and-far`, implementation 2b8089e2d4b6f7104bd8816e8f1ec3da30ea7c86. Refs #170. State `needs-claude-review`. [Approval](06-approval.md) covers [v2](05-spec-v2.md). **Do not merge until the comparison passes every rule.** Failure ends the attempt.

## Scope and acceptance

- Blank v4 uses the exact v2 text. The longest blank request in the ceiling test measures 2,583 UTF-8 bytes plus 1,024 allowance = 3,607 of 4,600. The frozen country and v3 instruction hashes still match. Only Chicago changes to $4,500.
- The paired tool creates an exclusive directory and start marker. It protects the original live path even if absent. Keep the same operator home and preserve both directories across runs. This is a local lock, not a distributed one.
- The existing cap already holds back 12 attempts at $0.001210 for the six speed searches. Comparison cap $0.095480, maximum 72 attempts costing $0.087120, combined worst case $0.101640 within $0.11. No price, retry, deadline or provider change.
- The offline scorer requires 36 matching IDs, accepted final attempts, complete distinct lists matching the journal, three lists per version and trip, and consistent typed judgements. It applies the time and cost tests in cents and counts hand judgements. Tests include strict gain, ties, 25%, exact budget, missing and refused data and directory protection.
- Q1–Q16 checked. Q2 size note for the cumulative PR: v1 evidence is retained, with 288 insertions in this revision for validation, scoring, the prompt and tests. No new dependencies, migrations or spec deviations.

## Claude runbook

From backend in the frozen environment, after independent review, use gpt-6-luna only. Run once with a persistent home. Never delete or reuse the old `~/.khondi/T0043/live` or the new `~/.khondi/T0043/live-v2`.

```sh
python -m evals.near_and_far --live
```

Read only `blind.jsonl` before recording decisions. Save `judgements.jsonl` in live-v2 with one JSON object per line for all 36 IDs. Example with a synthetic ID:

```json
{"id":"0123456789abcdef0123456789abcdef","mix":true,"affordable_near":true,"manual_ok":true}
```

Use actual JSON booleans. Apply v1 travel definitions. A mix requires practical near and far options both at or below budget. Mark affordable_near for a practical nearby option within budget. Mark manual_ok only for five usable different places, no far option above budget, no origin, clear cost error or impractical journey. Save before opening the key. Then run offline:

```sh
python -m evals.score_near_and_far "$HOME/.khondi/T0043/live-v2"
```

Require exit 0 and every check true. No paid calls by Codex. Claude review, exact-head CI, authenticated Anywhere Playwright (including keyboard, widths and axe), live comparison and post-merge speed check remain outstanding. No Clerk access authorized locally.

## Local evidence

Isolated Docker network namespace shared only by t43v2check, t43v2pg and t43v2redis, ENVIRONMENT=ci, PostgreSQL 16.16 and Redis 7.4.12. First run lacked the T0040 recording and frontend contract fixtures. Copied both into the test container. The second run had collected an earlier median test whose sample still had a 25% median. Corrected two of three maxima to exceed the threshold. Strict mypy caught two indirect imports, now direct.

```text
$ .venv/bin/ruff check .
All checks passed!
$ .venv/bin/ruff format --check .
63 files already formatted
$ .venv/bin/mypy --strict .
Success: no issues found in 63 source files
$ python -X utf8 scripts/check_diff_hygiene.py origin/main
Diff hygiene: no violations.
$ npm ci
added 377 packages, and audited 378 packages in 57s
4 vulnerabilities (2 moderate, 1 high, 1 critical)
$ npm run lint -- --max-warnings=0
✔ No ESLint warnings or errors
$ npm run typecheck
> tsc --noEmit
$ npm test -- --maxWorkers=2
 Test Files  17 passed (17)
      Tests  449 passed (449)
```

Dependency audit findings need separate triage. No lockfile changes.

Fake CLI smoke test with synthetic votes only. The temporary fixture writer assigned mix and affordable_near to new Chicago and New York rows and manual_ok to every row, as in test_saved_comparison. This tests the scorer, not travel quality.

```text
$ directory=$(python -m evals.near_and_far)
$ echo "$directory"
/root/.khondi/T0043/fake-b123e8b533eb48aeae9ffcdaca935bde
$ python /tmp/fake_votes.py "$directory"
$ wc -l "$directory"/*.jsonl
   180 total
$ python -m evals.score_near_and_far "$directory"
  "Detroit median": true,
  "Detroit airfare": true,
  "combined gain": true
}
```

Final backend suite includes unit and integration tests. The standard backend job excludes stack cases. Frontend build used ENVIRONMENT=ci and API_BASE_URL=http://api:8000. Keyless Playwright used a temporary copy of the existing config with Next on port 31443 because 3000 was occupied, BASE_URL=http://localhost:31443 and E2E_USE_EXISTING_BUILD=1.

```text
$ .venv/bin/pytest --cov --cov-fail-under=85
Required test coverage of 85% reached. Total coverage: 96.02%
========== 418 passed, 10 deselected, 30 warnings in 79.82s (0:01:19) ==========
$ npm run build
 ✓ Compiled successfully in 17.7s
 ✓ Generating static pages (12/12)
$ npm run test:client-bundle
ℹ pass 1
ℹ fail 0
$ npm run e2e -- --config playwright.t43.config.ts --grep '@keyless' --workers=2
  8 passed (7.1s)
```
