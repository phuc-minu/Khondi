# T0022 · Protected budget estimate API · Spec

| Field | Value |
| --- | --- |
| Task | T0022-estimate-api |
| Step | 1 · Spec (under approved ADR-0002 v2) |
| Author | Claude (architect) |
| For | Codex (implementation) |
| Date (UTC) | 2026-11-29 |
| Spec version | v1 |
| Related | #98, epic #94; [ADR-0002 v2](../../architecture/ADR-0002-signed-in-ai-budgeting.md) sections 3, 4, 6, 7, 8 and 10; builds on T0021 |

## Goal
`POST /v1/budget-estimates` turns a signed-in traveler's trip request into a validated, itemized estimate with server-computed totals, rejecting anything unauthenticated, invalid, over limit or over budget cap before any provider call.

## Context
Approved under ADR-0002 v2 (owner merge of #100, `d4c312b`) and the Product Owner's 2026-11-29 instruction to start T0021 and T0022. This PR is **stacked on T0021** (`codex/T0021-estimate-provider`) because it uses T0021's schemas, provider port and fixture adapter. It stays a draft until T0021 merges, then is retargeted to `main` and rebased (merge policy, stacked PRs). No Clerk account exists yet (owner decision O1), so everything here is tested with locally generated keys, and the endpoint fails closed when auth is not configured.

## Scope
**In scope**

1. **Settings** (`khondi_api/settings.py`, `.env.example`, `compose.yaml` pass-through if the api service lists env names explicitly):
   - `CLERK_JWT_KEY: SecretStr | None` (PEM public key; treated as config, but `SecretStr` keeps it out of reprs), `CLERK_AUTHORIZED_PARTIES: list[AnyHttpUrl]` (comma-separated in env, default empty).
   - `ESTIMATE_PROVIDER: Literal["fixture"] = "fixture"` (the vendor value arrives with T0025).
   - `ESTIMATE_DAILY_LIMIT: int = 20`, `ESTIMATE_MONTHLY_CAP_USD: Decimal = 20`, `ESTIMATE_PRICE_INPUT_PER_MTOK_USD: Decimal = 0`, `ESTIMATE_PRICE_OUTPUT_PER_MTOK_USD: Decimal = 0`, `ESTIMATE_MAX_INPUT_TOKENS: int = 4000`, `ESTIMATE_MAX_OUTPUT_TOKENS: int = 2000`. The defaults are the ADR's proposals; owner decision O4 may change them through the environment.
   - `ACCOUNT_LOG_HASH_KEY: SecretStr | None`.
2. **Session verification** (`khondi_api/auth.py`), a FastAPI dependency returning `VerifiedAccount(subject: str)`:
   - Bearer token from `Authorization` only (the browser never calls the API).
   - Networkless RS256 verification against `CLERK_JWT_KEY`: signature, `exp` and `nbf` with 5 seconds of leeway, `sub` present and non-empty, `azp` present and equal to one of `CLERK_AUTHORIZED_PARTIES`. Reject any other algorithm, including `none` and HS256.
   - **Library.** ADR section 3 prefers the official `clerk-backend-api` package, with PyJWT as the fallback if its dependency set fails review. Evaluate both and choose (Q12): name the version, licence, transitive dependencies, and how it restricts to session tokens and `azp`. Pin it in `uv.lock`. Whichever is chosen, the tests use the same verification path production uses.
   - Missing, malformed, invalid, expired or wrong-`azp` → `401 unauthenticated`. `CLERK_JWT_KEY` unset or `CLERK_AUTHORIZED_PARTIES` empty → `503 auth_not_configured`. Both happen **before the body is read**: the route takes the raw `Request`, runs the dependency first, and only then parses the body.
3. **Request parsing:** `EstimateRequest` extends T0021's `EstimateInput` with the two date rules, checked against today in `America/Chicago`: start not before today, start at most 365 days ahead. Parse with `model_validate_json` after auth. Failures → `422 invalid_input` with a `fields` list (`{field, message}`) and no echo of the submitted values. Confirm `zoneinfo.ZoneInfo("America/Chicago")` works in the api Docker image; if the slim image lacks tz data, add the `tzdata` package with a Q12 note.
4. **Database** (one Alembic revision `0002_estimate_limits`, SQLAlchemy 2 async, following `db.py` and the migration env):
   - `estimate_usage(subject text, day date, count int, primary key(subject, day))`.
   - `estimate_inflight(subject text primary key, started_at timestamptz)`.
   - `estimate_spend(month date primary key, spent_microdollars bigint not null default 0, reserved_microdollars bigint not null default 0)`.
   - `estimate_reservation(id uuid primary key, month date, amount_microdollars bigint, created_at timestamptz)`.
   - Grant the app role (`khondi_app`) only `SELECT, INSERT, UPDATE, DELETE` on these tables, like any future table; the migration runs as the schema owner.
5. **Admission, in this order, before any provider call** (each step its own short transaction):
   1. **In-flight:** insert `estimate_inflight(subject, now())`; on conflict take the row over only if `started_at` is older than 60 seconds. No row written → `429 limit_reached` (`reason: "in_flight"`). The row is deleted in a `finally` after the request.
   2. **Daily count:** `INSERT … ON CONFLICT (subject, day) DO UPDATE SET count = estimate_usage.count + 1 WHERE estimate_usage.count < :limit RETURNING count`. No row → `429 limit_reached` (`reason: "daily"`, `resets_at` = next UTC midnight). The same transaction deletes `estimate_usage` rows older than 30 days (ADR section 7 retention).
   3. **Spend reservation:** `max_cost = (ESTIMATE_MAX_INPUT_TOKENS × input price + ESTIMATE_MAX_OUTPUT_TOKENS × output price) × 2` (one retry). In one transaction: release reservations older than 10 minutes for the month (delete them and subtract from `reserved_microdollars`), upsert the month row, then `UPDATE estimate_spend SET reserved = reserved + :max WHERE month = :m AND spent + reserved + :max <= :cap`. No row updated → `503 provider_unavailable` (`reason: "paused"`), no provider call. Otherwise insert the `estimate_reservation` row.
   4. After the provider finishes, success or failure: one transaction deletes the reservation, subtracts it from `reserved`, and adds the actual cost from the returned usage (tokens × price) to `spent`.

   The ADR mentions a daily worker job for retention and stale reservations; this spec does both lazily inside the request path instead, because ADR-0001 runs no worker in the hosted environment. The outcomes (30-day retention, 10-minute stale release, a cap that cannot be exceeded) are unchanged.
6. **Estimate service** (`khondi_api/estimates/service.py`): call the provider; on `invalid_output` retry once, then `502 estimate_incomplete`; `timeout`, `rate_limited`, `unavailable` → `503 provider_unavailable` (`reason` = the kind). On success: each line's dollars → integer cents (`Decimal.quantize`, exact; no float anywhere), reject the estimate as `invalid_output` (and retry once) if any line exceeds 10 × the budget, sum `total_cents`, `difference_cents = budget_cents − total_cents`, `status` `under`/`on`/`over`. Build the ADR section 4 `BudgetEstimate` response, with `estimate_id` (UUID4), `generated_at` (UTC) and the fixed `label`.
7. **Route** `POST /v1/budget-estimates` in `khondi_api/estimates/routes.py`, included in `main.py`. All errors use one JSON shape `{"code": ..., "message": ..., ...}` with the codes above. The provider instance comes from a dependency keyed on `ESTIMATE_PROVIDER`, so tests can inject a counting fake through FastAPI's dependency override.
8. **Telemetry:** one log line per request through the shared logger with `estimate_id`, `outcome` (the response code or `ok`), `model`, `prompt_version`, token counts, `latency_ms`, `cost_microdollars`, and `account` = HMAC-SHA256 of the subject with `ACCOUNT_LOG_HASH_KEY` (omitted when the key is unset). Never the token, the raw subject, the body or the response. The existing request log line still records method, route, status and duration only.

**Out of scope:** Clerk account or keys (O1); the Next.js route handler and UI (T0024); the vendor adapter (T0025); storing trip inputs or results; any deployment.

## Acceptance criteria
1. No `Authorization` header, a malformed token, a bad signature, an expired token, a not-yet-valid token, a wrong `azp`, an HS256 or `none` token → `401 unauthenticated`. Auth not configured → `503 auth_not_configured`. In each case the provider fake's call count is 0 and no usage, in-flight or spend row changes. An invalid body with no token → 401, not 422.
2. A valid token with an invalid body → `422 invalid_input` with field errors, no provider call, no count change. Covers: past start date, start more than 365 days ahead, 0 and 15 nights, adults 0 and 9, children 7, budget 99 and 100,001, unknown destination, extra field.
3. Valid request with the fixture provider → `200` with six lines, cents that match the fixture exactly, `total_cents` 300000, and `difference_cents`/`status` correct for budgets below, equal to and above 3,000 dollars.
4. The 21st request in a UTC day (limit 20) → `429` with `reason: "daily"` and `resets_at`; rows older than 30 days are removed.
5. A second request for the same subject while one is in flight → `429` `reason: "in_flight"`; an in-flight row older than 60 seconds does not block.
6. **Cap:** with prices set so `max_cost` is a known amount and the cap a small multiple of it, N concurrent requests from different subjects (`asyncio.gather`, real PostgreSQL) never leave `spent + reserved` above the cap, and the excess requests get `503` `reason: "paused"` with no provider call. After completion, `reserved` is back to 0 and `spent` equals the sum of actual costs. A reservation older than 10 minutes is released.
7. `invalid_output` once then success → 200 (two provider calls); twice → `502 estimate_incomplete`. `timeout`, `rate_limited`, `unavailable` → `503 provider_unavailable` with the matching reason. A line above 10 × budget is treated as invalid output.
8. The log line has the listed fields and none of: token, raw subject, origin, dates, party, budget, body or response; `account` is the HMAC when the key is set and absent otherwise.
9. `ruff check`, `ruff format --check`, `mypy --strict`, `pytest --cov --cov-fail-under=85` (with PostgreSQL), and the stack suite pass; the migration upgrades and downgrades cleanly. Real output in the handoff (Q10).

## Test plan
| Criterion | Test type | What the test proves |
| --- | --- | --- |
| 1, 2 | pytest, FastAPI test client, RSA keys generated in the test | Auth and validation order; provider never called |
| 3, 7 | pytest with the T0021 fixture provider and a counting fake | Cents math, retries, error mapping |
| 4, 5, 6 | pytest against the CI PostgreSQL service | Limits, retention, concurrency-safe cap |
| 8 | pytest with `log_lines` | No personal or trip data in logs |
| 9 | CI backend and stack jobs | Standard checks and migration |

## Dependencies
One JWT verification package (`clerk-backend-api` or PyJWT with `cryptography`), chosen and justified in the handoff (Q12). Possibly `tzdata` (see Scope 3). Nothing else.

## Risks and open questions
- O4 may change the limit and cap defaults; they are environment settings, so no code change is needed.
- The diff may exceed 400 lines with tests (Q2). If the non-test code alone passes 400 lines, split the spend reservation (Scope 5.3–5.4, criterion 6) into a follow-up PR and say so in the handoff.

## Size
About 350 lines of code plus tests and one migration. One PR unless the split above applies.

## Approval
Covered by the Product Owner's approval of ADR-0002 v2 (merge of #100, `d4c312b`) and his instruction of 2026-11-29 to start T0021 and T0022. Codex records this in `02-approval.md`.
