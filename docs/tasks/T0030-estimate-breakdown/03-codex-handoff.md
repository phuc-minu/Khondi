# T0030 · Illustrative breakdown and any destination · Codex → Claude handoff

| Field | Value |
| --- | --- |
| Task | T0030-estimate-breakdown |
| Step | 3 · Implementation handoff |
| Author | Codex (senior developer) |
| For | Claude (code review and QA) |
| Date (UTC) | 2026-12-24 02:35 |
| Branch | `codex/T0030-estimate-breakdown` |
| Implementation commit | `72def94d22687fd3968b33717f282b6e0c6e0fca` |
| PR | [Draft PR for this branch](https://github.com/phuc-minu/Khondi/pulls?q=is%3Apr+head%3Acodex%2FT0030-estimate-breakdown) |
| State | `needs-claude-review` |

## What changed

- `EstimateInput` trims and validates free-text destinations. The v2 system prompt treats the destination and other fields as data. The adapters generate structured output schemas from the expanded provider model.
- The provider schema checks each item's USD precision and reconciles the breakdown. The service rechecks the serialized cents, computes the total and uses the existing invalid-output retry and incomplete-estimate path. The fixture and comparison cases use the new contract.
- `/budget` collects a destination with a visible hint. Each cost row keeps its basis and adds a keyboard-operable disclosure with the explanation and itemized costs. The disclosure state and controlled row are exposed to assistive technology.
- Application and Compose defaults use ceilings of 4,600 input tokens and 5,000 output tokens. The $20 monthly cap, 20-per-day limit and two-attempt reservation formula are unchanged.

## Acceptance criteria

| # | Status | Evidence |
| --- | --- | --- |
| 1 | Done locally | `test_estimate_provider.py`, `test_estimate_api.py` and frontend contract and route tests cover trimming, 2/80-character boundaries, destination field errors and instruction-like text. Both mock adapter tests assert the system prompt and the user JSON travel in separate fields. |
| 2 | Done locally | Provider tests reject invalid shapes and both adapters reject a one-cent mismatch. The signed API integration test returns `502 estimate_incomplete` after two mismatches. The shared success fixture matches the response line for line. |
| 3 | Component verified locally. Signed-in `/budget` pending CI. | The checked-in browser tests cover the form and all category disclosures, focus, label, no horizontal scroll, and axe. The credential-free browser run exercised the same component against a local intercepted response at 320 and 390 px. |
| 4 | Done locally | Both SDK adapters exercised through `httpx.MockTransport`. The fixture and mock token measurements and reservation impact are below. |
| 5 | Local checks complete. Full PR CI pending. | Command output below. The local Python suite used PostgreSQL and Redis with the same settings as the CI backend job. |
| 6 | Claude after merge | Paid comparison and resulting model decision are assigned to Claude in [spec v1](01-spec.md). |

## Commands run and real output

Backend commands ran in a Linux Python 3.12.10 container with the frozen backend dependencies and isolated PostgreSQL 16 and Redis 7.4. The first coverage run had a readiness failure because the services were on separate container IPs, and the Anthropic max-input test found that 4,500 tokens was too low. The rerun used CI loopback ports and the corrected 4,600 ceiling.

```text
$ ruff check .
All checks passed!
$ ruff format --check .
48 files already formatted
$ mypy --strict --cache-dir /tmp/khondi-t0030-mypy .
Success: no issues found in 48 source files
$ python -m pytest --cov --cov-fail-under=85
collected 197 items / 8 deselected / 189 selected
Required test coverage of 85% reached. Total coverage: 92.96%
=============== 189 passed, 8 deselected, 30 warnings in 41.20s ================
$ python -m pytest --cov-reset --cov=khondi_api --cov-fail-under=85
Required test coverage of 85% reached. Total coverage: 96.90%
=============== 189 passed, 8 deselected, 30 warnings in 32.29s ================
```

The 8 deselections come from the existing `stack` marker filter. The separate Compose `stack` suite and the GitHub Actions `images` and `secret-scan` jobs await CI.

```text
$ ruff check scripts
All checks passed!
$ ruff format --check scripts
4 files already formatted
$ mypy --strict --cache-dir /tmp/khondi-t0030-repo-mypy scripts
Success: no issues found in 4 source files
$ python -m pytest -q scripts/tests
.......................................................                  [100%]
55 passed in 0.39s
$ python scripts/check_diff_hygiene.py origin/main
Diff hygiene: no violations.
```

```text
$ npm run lint -- --max-warnings=0
✔ No ESLint warnings or errors
$ npm run typecheck
> tsc --noEmit
$ npm test
 Test Files  12 passed (12)
      Tests  112 passed (112)
$ npm run build
 ✓ Compiled successfully in 36.9s
 ✓ Generating static pages (10/10)
$ npm run test:client-bundle
✔ built client assets contain no Clerk secret names or key values (57.6116ms)
ℹ pass 1
ℹ fail 0
```

Signed-in Playwright awaits the Clerk development configuration in CI. The local Playwright run used a temporary Next.js route rendering the same `BudgetPlanner` in the site layout and intercepted its budget POST with `budget-estimate.json`. It used the checked-in keyboard and axe assertions, with a second viewport at 390 px. The public demo and keyless tests used their normal routes.

```text
$ npm run e2e -- --grep '@keyless|public demo offers|keeps keyboard' --workers=2 --retries=0
Running 10 tests using 2 workers
  ok  9 [mobile] › e2e\keyless.spec.ts:3:1 › account routes fail closed without a session cookie in the site shell @keyless (1.1s)
  ok  8 [mobile] › e2e\budget.spec.ts:238:1 › keeps keyboard at 390px, focus and axe behavior usable through validation, submission and result (9.4s)
  ok 10 [mobile] › e2e\keyless.spec.ts:14:1 › budget API fails closed with JSON @keyless (89ms)
  10 passed (29.4s)
```

An earlier local run at `127.0.0.1` returned 200 instead of 503 for the keyless page rewrite. The final run used the production build and `localhost`, matching CI's test hostname. Its passes include the 320 and 390 px keyboard and axe checks in both browser projects.

## Token measurements and reservation impact

Measured offline using the serialized request bodies from both SDKs through `httpx.MockTransport`. The 23 inputs were the 20 comparison cases, Costa Rica, an 80-code-point emoji destination and two 80-character fields with JSON-escaped control characters. The output was the recorded fixture or a valid, indented stress response with the maximum item and text sizes. The temporary `gpt-tokenizer@3.4.0` measurement counted each actual JSON payload with `o200k_base` and `cl100k_base`, using the higher count to size the defaults. The fixture and mocks report synthetic usage counters of 250 input and 350 output tokens. Those counters exercise accounting. Tokenizing the payloads measures their size separately.

```text
$ node measure.cjs wire.json
openai cases=23 max preflight bound=4326
o200k_base input components peak=1082 full wire input peak=1308 wire framing token delta peak=226 wire framing bytes delta peak=437 fixture output=736 stress output=3042
cl100k_base input components peak=1065 full wire input peak=1289 wire framing token delta peak=224 wire framing bytes delta peak=437 fixture output=751 stress output=3049
anthropic cases=23 max preflight bound=4513
o200k_base input components peak=1144 full wire input peak=1351 wire framing token delta peak=207 wire framing bytes delta peak=358 fixture output=736 stress output=3042
cl100k_base input components peak=1125 full wire input peak=1333 wire framing token delta peak=208 wire framing bytes delta peak=358 fixture output=751 stress output=3049
replayed usage fields: 250 input / 350 output
```

Keep the provisional **1,024-token framing allowance**. The measured SDK wire wrapper adds at most 226 proxy tokens or 437 bytes over the system, user and schema components. The allowance also covers vendor-internal framing and structured-output instructions, whose billed size the mocks cannot measure. The largest preflight bound was 4,513, which fits the 4,600 default. The 5,000 output default gives 1,951 tokens of headroom over the largest measured output. Hosted token counts, hidden reasoning and truncation still need the Scope 6 run.

The table divides the $20 monthly cap by the worst-case reservation for two attempts, using the rates recorded in the [T0029 model decision](../T0029-openai-adapter/05-model-decision.md). Actual completed volume depends on settled usage, since the ledger releases unused reservation. Existing explicit ceiling overrides still take precedence over the new defaults.

| Model | USD per million input / output | Old reservation and full-cost requests | New reservation and full-cost requests |
| --- | --- | --- | --- |
| `gpt-6-luna` | $0.10 / $0.50 | $0.002800 and 7,142 | $0.005920 and 3,378 |
| `claude-sonnet-5-5` | $2.00 / $10.00 | $0.056000 and 357 | $0.118400 and 168 |

## Quality rules self-check

- Q1–Q5 and Q11–Q13. Production and configuration account for 224 changed lines. The full diff is larger because the provider, API, frontend contract and browser tests and their fixtures change together. There are no new project dependencies.
- Q6–Q10. Typed validation rejects invalid input, invalid output and arithmetic mismatches. The tests retain existing error, retry and spend assertions and cover the new behavior. The local output and CI gaps are recorded above.
- Q14–Q16. Existing structured telemetry records outcome and usage. A regression assertion checks that the destination stays out of request logs. Build and quality gates are unchanged. Local provider exercise used the fixture and mock transports.

## Spec interpretations and follow-ups

- `amount_usd` is the provider field. The browser API uses `amount_cents` for both the parent category and each breakdown item, consistent with the existing API's integer-cent amounts. Zero-cost lines carry one zero-cost item to meet the list minimum.
- The spec keeps U.S. origins and free-text destination validation. The origin retains the existing length check and U.S. form guidance and prompt instruction. There is no geographic verification in the current API. The historic New Orleans suite includes a Québec City origin. Its inputs other than the destination spelling remain intact so the approved bands still describe the same cases.
- Scope 6 requires two models, additional cases with a different plausibility check and a $2.00 hard cap. The current comparison CLI retains its T0029 model list, New Orleans bands and $5.00 cap. Claude needs a Scope 6 runner or equivalent settings that enforce the approved selection, bands and cap before a paid run.
- T0031 is sequenced after the T0030 merge.
