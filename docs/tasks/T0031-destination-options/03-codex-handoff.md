# T0031 · Five destination options · Codex → Claude handoff

| Field | Value |
| --- | --- |
| Task | T0031-destination-options |
| Step | 3 · Implementation handoff |
| Author | Codex (senior developer) |
| For | Claude (code review and QA) |
| Date (UTC) | 2026-12-24 03:21 |
| Branch | `codex/T0031-destination-options` |
| Implementation commit | `d072301cfa5c1b14df66cf695186ddc65efabe79` |
| PR | [Draft PR for this branch](https://github.com/phuc-minu/Khondi/pulls?q=is%3Apr+head%3Acodex%2FT0031-destination-options) |
| State | `needs-claude-review` |

## What changed

- The API accepts a blank, omitted, `null` or case-insensitive “Anywhere” destination. The v3 prompt uses one JSON schema and asks for five named places for a `null` destination or a single option for a named place. The API checks the count, rejects duplicate names and invalid breakdowns, and computes totals and budget differences. Invalid output follows the existing retry and `502 estimate_incomplete` path.
- `/budget` shows a named estimate directly or a list of five estimates. Opening a card focuses its detail heading. Returning focuses the same card, and editing retains the original form values. Each estimate carries the AI-estimate label and asks travelers to check official sources for visa, health and safety information in the details.
- The fixture provider supplies five deterministic destinations. The browser stub serves the shared success and error fixtures. The existing model comparison reads the single named option and checks the original New Orleans bands.

## Acceptance criteria

| # | Status | Evidence |
| --- | --- | --- |
| 1 | Passed locally | API tests cover blank, omitted, “Anywhere” and named destinations, dollar and cent reconciliation, ranking, wrong-mode counts and the incomplete error. Provider schema tests reject zero, two, six and duplicate options. Both adapters exercise five-option responses through `httpx.MockTransport`. |
| 2 | Passed locally with fixture and mocks | API tests verify one call and one daily unit per report, spend settlement and the two-attempt reservation at its exact boundary. Concurrent open-ended requests each hold one reservation. The stack test covers blocked requests and provider log counts for both modes. |
| 3 | Component passed locally. Signed-in `/budget` awaits CI. | Chromium Playwright and axe ran at 320 and 390 px with a local `BudgetPlanner` harness. The checked-in browser suite uses the signed-in route and checks the same focus and navigation behavior. |
| 4 | Local gates passed. PR CI pending. | Command output below. Estimate providers were exercised through the fixture provider and mock HTTP transports. |
| 5 | Claude after merge | Scope 5 calls for the paid comparison under its $2.00 cap. |

## Commands run and real output

Backend checks ran in a Linux CPython 3.12.10 container with frozen dependencies and isolated PostgreSQL 16 and Redis 7.4 at the CI loopback addresses. An initial coverage attempt hit the read-only bind mount. The final runs set `COVERAGE_FILE` under `/tmp` and `ENVIRONMENT=ci`. The first run that reached the tests also identified the T0030 reservation-boundary expectations in the SDK retry test, which now use the T0031 ceilings.

```text
$ ruff check --no-cache .
All checks passed!
$ ruff format --check --no-cache .
48 files already formatted
$ mypy --strict --cache-dir /tmp/t0031-mypy .
Success: no issues found in 48 source files
$ python -m pytest -o cache_dir=/tmp/t0031-pytest --cov --cov-fail-under=85 --tb=short
collected 213 items / 9 deselected / 204 selected
Required test coverage of 85% reached. Total coverage: 93.67%
=============== 204 passed, 9 deselected, 29 warnings in 26.50s ================
$ python -m pytest -o cache_dir=/tmp/t0031-pytest --cov-reset --cov=khondi_api --cov-fail-under=85 --tb=short
Required test coverage of 85% reached. Total coverage: 97.01%
=============== 204 passed, 9 deselected, 30 warnings in 43.70s ================
```

The normal backend suite deselects `stack`. For the separate stack suite, collection with `STACK_CLERK_SIGNING_KEY_FILE` unset left out the two `fixture_stack` cases. Setting the variable for collection selected both. Full Compose stack execution and the GitHub Actions image and secret-scan jobs await CI.

```text
$ pytest -o cache_dir=/tmp/t0031-pytest -m stack --no-cov --collect-only -q
7/213 tests collected (206 deselected) in 5.06s
$ STACK_CLERK_SIGNING_KEY_FILE=/tmp/collection-only pytest -o cache_dir=/tmp/t0031-pytest -m stack --no-cov --collect-only -q
9/213 tests collected (204 deselected) in 2.18s
$ ruff check --no-cache scripts
All checks passed!
$ ruff format --check --no-cache scripts
4 files already formatted
$ mypy --strict --cache-dir /tmp/t0031-script-mypy scripts
Success: no issues found in 4 source files
$ python -m pytest -o cache_dir=/tmp/t0031-repo-pytest -q scripts/tests
.......................................................                  [100%]
55 passed in 0.22s
$ python -X utf8 scripts/check_diff_hygiene.py origin/main
Diff hygiene: no violations.
```

```text
$ npm run lint -- --max-warnings=0
✔ No ESLint warnings or errors
$ npm run typecheck
> tsc --noEmit
$ npm test
 Test Files  12 passed (12)
      Tests  116 passed (116)
$ npm run build
 ✓ Compiled successfully in 3.4s
 ✓ Generating static pages (10/10)
$ npm run test:client-bundle
✔ built client assets contain no Clerk secret names or key values (40.1193ms)
ℹ pass 1
ℹ fail 0
```

The local browser harness rendered `BudgetPlanner` in the normal site shell on a temporary route. Playwright intercepted the budget POST and forwarded it to the checked-in local fixture stub. It ran the keyboard, focus, axe, named-result, five-option and error assertions in both Chromium projects. The public demo and keyless tests used their normal routes. The initial harness run exited with `API_BASE_URL is missing or invalid`. The passing run supplied the fixture stub URL, used the production build on `localhost` and selected the local component cases by tag. Signed-in `/budget`, the Clerk session tests and the full workflow were left to CI.

```text
$ npm run e2e -- --config playwright.t0031-local.config.ts --grep '@keyless|public demo offers|@offline' --workers=2 --retries=0
Running 14 tests using 2 workers
  ok  9 [desktop] › e2e\t0031-offline-budget.spec.ts:128:1 › @offline › opens five destination ideas and returns to the same trip without another request (4.0s)
  ok 10 [mobile] › e2e\t0031-offline-budget.spec.ts:128:1 › @offline › opens five destination ideas and returns to the same trip without another request (4.5s)
  ok 14 [mobile] › e2e\t0031-offline-budget.spec.ts:245:1 › @offline › renders upstream field and service errors without displaying an estimate (9.5s)

  14 passed (38.5s)
```

## Token measurements and reservation impact

Both SDKs sent their real serialized request bodies to `httpx.MockTransport`. Each vendor ran the 20 New Orleans inputs plus five edge cases with an open-ended destination, 80 emoji or 80 JSON-escaped control characters in one or both place fields. A temporary `gpt-tokenizer@3.4.0` script counted the complete requests and the structured model JSON using `o200k_base` and `cl100k_base`. The five-option outputs were the fixture provider's replay and a separately validated stress response with six items for each nonzero category, concise explanations and three assumptions per option, in compact and indented JSON. The fixture's synthetic usage fields exercise accounting independently of these measurements.

```text
$ node measure.cjs wire.json
openai cases=25 five-option cases=3 preflight all=5016 five=4538
o200k_base wire all=1461 five=1142 framing delta=226 fixture out=2510 stress compact=4892 stress indented=7166
cl100k_base wire all=1435 five=1116 framing delta=224 fixture out=2548 stress compact=4975 stress indented=7286
anthropic cases=25 five-option cases=3 preflight all=5254 five=4776
o200k_base wire all=1520 five=1201 framing delta=207 fixture out=2510 stress compact=4892 stress indented=7166
cl100k_base wire all=1495 five=1176 framing delta=208 fixture out=2548 stress compact=4975 stress indented=7286
Fixture usage counters: 250 input / 350 output
```

Use **5,500 input tokens** and **8,000 output tokens**. The input ceiling clears the highest conservative preflight bound of 5,254, including the existing 1,024-token framing allowance. The largest measured wire framing delta was 226 proxy tokens. The output ceiling covers the 7,286-token stress response with 714 tokens of headroom. The schema permits more text than can always fit within 8,000 tokens. The prompt asks for concise, compact output, and a truncated response follows the invalid-output path. Scope 5 must verify real billed tokens, any hidden reasoning, and whether the complete five-option responses fit the existing timeout and output ceiling.

The table shows how many requests would fit in $20 if every request consumed its maximum two-attempt reservation. The ledger releases unused reservation when it settles the request. Both named and open-ended requests use the configured ceilings. The monthly and daily limits stay at $20 and 20 requests. Rates come from the [T0029 model decision](../T0029-openai-adapter/05-model-decision.md).

| Model | USD per million input / output | T0030 reservation and requests | T0031 reservation and requests |
| --- | --- | --- | --- |
| `gpt-6-luna` | $0.10 / $0.50 | $0.005920 and 3,378 | $0.009100 and 2,197 |
| `claude-sonnet-5-5` | $2.00 / $10.00 | $0.118400 and 168 | $0.182000 and 109 |

## Spec interpretations and follow-ups

- D3 says both “sorted by total” and “the one closest to the budget first.” The server ranks by absolute distance from the budget, using the lower total first when distances tie. Estimates can exceed the budget and show the difference.
- A named estimate must match the requested name after normalization. Duplicate checks use Unicode normalization, case folding and whitespace normalization. Geographic diversity is a prompt requirement. The implementation validates names and costs with the supplied data and uses no geographic lookup.
- The `Anywhere` input value is recognized even when typed with surrounding whitespace or mixed case. The form keeps the free-text field and the specified blank-field hint.
- The old comparison still scores the single New Orleans estimate against its existing bands. Claude owns the new corpus, the hard $2.00 comparison limit and the report.

## Quality rules self-check

- Q1–Q5 and Q11–Q13. Production and configuration account for 340 changed lines. The overall diff is larger because both SDK test suites, the API, frontend and browser tests, and the expanded fixture payloads change together. The measurement used a temporary tokenizer outside the repository. Project dependencies are unchanged.
- Q6–Q10. The contract validates both modes and rejects incomplete responses. Tests preserve the prior retry, error, accounting and privacy assertions. The two fixture stack cases use the existing T0026 deselection behavior. Local output and CI gaps are recorded above.
- Q14–Q16. Logs still record request outcomes and token counts through the existing structured loggers. Quality gates and authentication rules are unchanged. The estimates and SDK requests exercised locally used fixtures and mock transports.
