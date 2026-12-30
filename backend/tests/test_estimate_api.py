import asyncio
import hmac
import json
import socket
from collections.abc import Iterator
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from uuid import UUID
from zoneinfo import ZoneInfo

import jwt
import pytest
import uvicorn
from alembic import command
from anthropic import AsyncAnthropic
from conftest import LogLines, admin, fetch_value
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
from fastapi.testclient import TestClient
from httpx import (
    ASGITransport,
    AsyncClient,
    ConnectError,
    MockTransport,
    ReadTimeout,
    Request,
    Response,
)
from openai import AsyncOpenAI
from sqlalchemy.ext.asyncio import AsyncEngine
from test_anthropic_estimates import MODEL, synthetic_message
from test_budget_contract import assert_budget_error_contract
from test_estimate_provider import lines as sample_lines
from test_estimate_provider import option as sample_option
from test_openai_estimates import MODEL as OPENAI_MODEL
from test_openai_estimates import synthetic_response

from khondi_api.estimates.fixture import FixtureEstimateProvider
from khondi_api.estimates.limits import settle
from khondi_api.estimates.provider import parse_provider_output
from khondi_api.estimates.routes import get_provider
from khondi_api.estimates.schemas import (
    EstimateInput,
    ProviderEstimate,
    ProviderFailure,
    ProviderResult,
    ProviderSuccess,
)
from khondi_api.main import app
from khondi_api.migrate import alembic_config
from khondi_api.settings import get_settings

PATH = "/v1/budget-estimates"
PARTY = "https://web.example"
SUBJECT = "test-subject"
ORIGIN = "Test City"


@pytest.fixture(scope="module")
def private_key() -> rsa.RSAPrivateKey:
    return rsa.generate_private_key(public_exponent=65537, key_size=2048)


def claims(subject: str = SUBJECT) -> dict[str, object]:
    now = int(datetime.now(UTC).timestamp())
    return {"sub": subject, "sid": "test-session", "azp": PARTY, "exp": now + 120, "nbf": now}


def bearer(key: rsa.RSAPrivateKey, subject: str = SUBJECT) -> dict[str, str]:
    return {"Authorization": f"Bearer {jwt.encode(claims(subject), key, algorithm='RS256')}"}


# Far enough ahead that the date can never match a log timestamp's UTC date.
DISTANT = 10


def trip(start_in: int = 1, nights: int = 3, **overrides: object) -> dict[str, object]:
    start = datetime.now(ZoneInfo("America/Chicago")).date() + timedelta(days=start_in)
    return {
        "origin": ORIGIN,
        "destination": "Tokyo",
        "start_date": start.isoformat(),
        "end_date": (start + timedelta(days=nights)).isoformat(),
        "adults": 2,
        "children": 0,
        "budget_usd": 3000,
        **overrides,
    }


@pytest.fixture
def configured(monkeypatch: pytest.MonkeyPatch, private_key: rsa.RSAPrivateKey) -> Iterator[None]:
    key = private_key.public_key().public_bytes(Encoding.PEM, PublicFormat.SubjectPublicKeyInfo)
    monkeypatch.setenv("ENVIRONMENT", "ci")
    monkeypatch.setenv("CLERK_JWT_KEY", key.decode())
    monkeypatch.setenv("CLERK_AUTHORIZED_PARTIES", f"https://second.example, {PARTY}")
    monkeypatch.delenv("ACCOUNT_LOG_HASH_KEY", raising=False)
    monkeypatch.setenv("DIAGNOSTICS_ENABLED", "false")
    get_settings.cache_clear()
    try:
        yield
    finally:
        app.dependency_overrides.pop(get_provider, None)
        get_settings.cache_clear()


@pytest.fixture
def database(fresh_database: str, monkeypatch: pytest.MonkeyPatch, configured: None) -> str:
    monkeypatch.setenv("DATABASE_URL", fresh_database)
    monkeypatch.setenv("MIGRATIONS_DATABASE_URL", fresh_database)
    command.upgrade(alembic_config(), "head")
    return fresh_database


@pytest.mark.integration
@pytest.mark.parametrize(
    ("cap", "scenario", "status", "cost", "calls"),
    [
        ("0.026999", "no_capacity", 503, 0, 0),
        ("0.027", "retry", 502, 14100, 2),
        ("0.027", "server_error", 503, 27000, 2),
        ("0.027", "connection", 503, 27000, 2),
        ("0.027", "overloaded", 503, 27000, 2),
        ("0.027", "timeout", 503, 13500, 1),
        ("0.027", "second_timeout", 503, 14100, 2),
        ("0.027", "over_ceiling", 503, 0, 0),
    ],
)
@pytest.mark.parametrize("vendor", ["anthropic", "openai"])
def test_live_adapter_keeps_api_reservation_across_service_retry(
    database: str,
    private_key: rsa.RSAPrivateKey,
    monkeypatch: pytest.MonkeyPatch,
    cap: str,
    scenario: str,
    status: int,
    cost: int,
    calls: int,
    vendor: str,
) -> None:
    monkeypatch.setenv("ESTIMATE_PROVIDER", vendor)
    monkeypatch.setenv("ESTIMATE_MODEL", OPENAI_MODEL if vendor == "openai" else MODEL)
    monkeypatch.setenv("ESTIMATE_PRICE_INPUT_PER_MTOK_USD", "1")
    monkeypatch.setenv("ESTIMATE_PRICE_OUTPUT_PER_MTOK_USD", "1")
    monkeypatch.setenv("ESTIMATE_MONTHLY_CAP_USD", cap)
    if scenario == "over_ceiling":
        monkeypatch.setenv("ESTIMATE_MAX_INPUT_TOKENS", "1")
    wire: list[Request] = []

    def synthetic(request: Request) -> Response:
        wire.append(request)
        if scenario == "connection":
            raise ConnectError("synthetic connection failure", request=request)
        if scenario in {"server_error", "overloaded"}:
            return Response(529 if scenario == "overloaded" else 500, json={"type": "error"})
        if scenario == "timeout" or (scenario == "second_timeout" and len(wire) == 2):
            raise ReadTimeout("synthetic timeout", request=request)
        if scenario == "retry" and len(wire) == 1:
            return Response(429, headers={"retry-after-ms": "1"}, json={"type": "error"})
        payload = (
            synthetic_response("{") if vendor == "openai" else synthetic_message("{", "end_turn")
        )
        return Response(200, json=payload)

    def client_factory() -> AsyncAnthropic | AsyncOpenAI:
        client_type = AsyncOpenAI if vendor == "openai" else AsyncAnthropic
        return client_type(
            api_key="synthetic",
            http_client=AsyncClient(transport=MockTransport(synthetic)),
            timeout=20,
            max_retries=1,
        )

    monkeypatch.setattr(f"khondi_api.main.make_{vendor}_client", client_factory)
    with TestClient(app) as client:
        response = client.post(PATH, headers=bearer(private_key), json=trip())
        if cost:
            denied = client.post(PATH, headers=bearer(private_key), json=trip())
            assert denied.status_code == 503
            assert denied.json()["reason"] == "paused"
    assert response.status_code == status
    assert not hasattr(app.state, "estimate_client")
    assert len(wire) == calls
    assert all(request.headers["x-stainless-retry-count"] == "0" for request in wire)
    assert (
        asyncio.run(fetch_value(database, "SELECT spent_microdollars FROM estimate_spend")) == cost
    )
    assert (
        asyncio.run(fetch_value(database, "SELECT reserved_microdollars FROM estimate_spend")) == 0
    )


@pytest.mark.integration
@pytest.mark.parametrize("vendor", ["openai", "anthropic"])
@pytest.mark.parametrize("retry", [False, True])
@pytest.mark.parametrize("disconnect", [False, True])
def test_interrupted_adapter_settles(
    database: str,
    private_key: rsa.RSAPrivateKey,
    monkeypatch: pytest.MonkeyPatch,
    vendor: str,
    retry: bool,
    disconnect: bool,
) -> None:
    monkeypatch.setenv("ESTIMATE_PROVIDER", vendor)
    monkeypatch.setenv("ESTIMATE_MODEL", OPENAI_MODEL if vendor == "openai" else MODEL)
    monkeypatch.setenv("ESTIMATE_PRICE_INPUT_PER_MTOK_USD", "1")
    monkeypatch.setenv("ESTIMATE_PRICE_OUTPUT_PER_MTOK_USD", "1")
    entered = asyncio.Event()
    release = asyncio.Event()
    calls = 0

    async def synthetic(request: Request) -> Response:
        nonlocal calls
        calls += 1
        if retry and calls == 1:
            payload = (
                synthetic_response("{")
                if vendor == "openai"
                else synthetic_message("{", "end_turn")
            )
            return Response(200, json=payload)
        entered.set()
        await release.wait()
        raise ReadTimeout("no usage after disconnect", request=request)

    def client_factory() -> AsyncAnthropic | AsyncOpenAI:
        client_type = AsyncOpenAI if vendor == "openai" else AsyncAnthropic
        return client_type(
            api_key="synthetic", http_client=AsyncClient(transport=MockTransport(synthetic))
        )

    monkeypatch.setattr(f"khondi_api.main.make_{vendor}_client", client_factory)

    async def exercise() -> None:
        async with app.router.lifespan_context(app):
            if disconnect:
                # Closing a real socket does not cancel the server's provider coroutine.
                with socket.socket() as listener:
                    listener.bind(("127.0.0.1", 0))
                    server = uvicorn.Server(
                        uvicorn.Config(app, lifespan="off", log_config=None, ws="none")
                    )
                    running = asyncio.create_task(server.serve(sockets=[listener]))
                    try:
                        while not server.started:
                            if running.done():
                                await running
                                raise AssertionError("server did not start")
                            await asyncio.sleep(0.01)
                        _, writer = await asyncio.open_connection(*listener.getsockname())
                        body = json.dumps(trip()).encode()
                        token = bearer(private_key)["Authorization"]
                        headers = (
                            f"POST {PATH} HTTP/1.1\r\nHost: localhost\r\nAuthorization: {token}\r\n"
                            f"Content-Type: application/json\r\nContent-Length: {len(body)}\r\n\r\n"
                        )
                        try:
                            writer.write(headers.encode() + body)
                            await writer.drain()
                            await entered.wait()
                        finally:
                            writer.close()
                            await writer.wait_closed()
                    finally:
                        release.set()
                        server.should_exit = True
                        await running
            else:
                async with AsyncClient(
                    transport=ASGITransport(app=app), base_url="http://test"
                ) as client:
                    task = asyncio.create_task(
                        client.post(PATH, json=trip(), headers=bearer(private_key))
                    )
                    await entered.wait()
                    task.cancel()
                    with pytest.raises(asyncio.CancelledError):
                        await task
        assert calls == 1 + int(retry)
        spent = await fetch_value(database, "SELECT spent_microdollars FROM estimate_spend")
        assert spent == (14100 if retry else 13500)
        assert await fetch_value(database, "SELECT reserved_microdollars FROM estimate_spend") == 0
        assert await fetch_value(database, "SELECT count(*) FROM estimate_inflight") == 0

    asyncio.run(asyncio.wait_for(exercise(), timeout=15))


class CountingProvider:
    def __init__(self, *results: ProviderResult) -> None:
        self.results = results
        self.calls = 0

    async def estimate(self, request: EstimateInput) -> ProviderResult:
        self.calls += 1
        if self.results:
            return self.results[self.calls - 1]
        return await FixtureEstimateProvider().estimate(request)


class GatedProvider(CountingProvider):
    def __init__(self, parallel: int) -> None:
        super().__init__()
        self.parallel = parallel
        self.started = asyncio.Event()
        self.release = asyncio.Event()

    async def estimate(self, request: EstimateInput) -> ProviderResult:
        result = await super().estimate(request)
        if self.calls == self.parallel:
            self.started.set()
        await self.release.wait()
        return result


@pytest.mark.integration
def test_small_budget_estimate_succeeds_on_first_attempt(
    database: str, private_key: rsa.RSAPrivateKey
) -> None:
    payload = trip(
        nights=1, origin="Detroit", destination="New Orleans", adults=4, children=4, budget_usd=100
    )
    original = asyncio.run(
        FixtureEstimateProvider().estimate(EstimateInput.model_validate(payload))
    )
    assert isinstance(original, ProviderSuccess)
    lines = [
        {
            **line,
            "amount_usd": amount,
            "breakdown": [{"label": line["category"], "amount_usd": amount}],
        }
        for line, amount in zip(sample_lines(), (1200, 300, 0, 0, 0, 0), strict=True)
    ]
    estimate = ProviderEstimate.model_validate(
        {
            "options": [
                sample_option("New Orleans", lines=lines, summary="The trip is under budget.")
            ]
        }
    )
    result = ProviderSuccess(estimate=estimate, usage=original.usage)
    fake = CountingProvider(result, result)
    app.dependency_overrides[get_provider] = lambda: fake
    with TestClient(app) as client:
        response = client.post(PATH, json=payload, headers=bearer(private_key))

    assert response.status_code == 200, response.text
    assert fake.calls == 1
    (option,) = response.json()["options"]
    assert (option["total_cents"], option["difference_cents"], option["status"]) == (
        150_000,
        -140_000,
        "over",
    )
    assert option["summary"] == "The estimated total is $1,400 over your $100 budget."


@pytest.mark.parametrize(
    ("parties", "status", "code"),
    [("", 503, "auth_not_configured"), ("https://web.example", 401, "unauthenticated")],
)
def test_auth_precedes_body(
    monkeypatch: pytest.MonkeyPatch, parties: str, status: int, code: str
) -> None:
    monkeypatch.setenv("ENVIRONMENT", "ci")
    monkeypatch.setenv("DATABASE_URL", "postgresql://localhost/test")
    monkeypatch.setenv("REDIS_URL", "redis://localhost")
    monkeypatch.setenv("CLERK_AUTHORIZED_PARTIES", parties)
    monkeypatch.setenv("CLERK_JWT_KEY", "test public key" if parties else "")
    get_settings.cache_clear()
    try:
        with TestClient(app) as client:
            response = client.post(PATH, content=b"invalid-json")
        assert response.status_code == status
        assert response.json()["code"] == code
        assert_budget_error_contract(response)
    finally:
        get_settings.cache_clear()


@pytest.mark.integration
def test_rejected_requests_do_not_write_or_call_provider(
    database: str,
    private_key: rsa.RSAPrivateKey,
) -> None:
    fake = CountingProvider()
    app.dependency_overrides[get_provider] = lambda: fake
    wrong_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    now = int(datetime.now(UTC).timestamp())
    tokens = [
        "bad-token",
        jwt.encode(claims(), wrong_key, algorithm="RS256"),
        jwt.encode(claims(), "test-only-hmac-key-" * 3, algorithm="HS256"),
        jwt.encode(claims(), "", algorithm="none"),
    ]
    rejected_claims: list[dict[str, object]] = [
        {"exp": now - 10},
        {"nbf": now + 10},
        {"azp": "https://wrong.example"},
        {"sub": ""},
        {"sid": ""},
        {"exp": []},
        {"sts": "pending"},
    ]
    for changes in rejected_claims:
        tokens.append(jwt.encode(claims() | changes, private_key, algorithm="RS256"))
    for missing in ("exp", "nbf", "sub", "azp", "sid"):
        payload = claims()
        del payload[missing]
        tokens.append(jwt.encode(payload, private_key, algorithm="RS256"))
    with TestClient(app) as client:
        for header in ({}, *({"Authorization": f"Bearer {token}"} for token in tokens)):
            response = client.post(PATH, content=b"invalid", headers=header)
            assert response.status_code == 401
            assert response.json()["code"] == "unauthenticated"
        valid_header = bearer(private_key)
        bad_trips = [
            trip(start_in=-1),
            trip(start_in=366),
            trip(nights=0),
            trip(nights=15),
            trip(adults=0),
            trip(adults=9),
            trip(children=7),
            trip(budget_usd=99),
            trip(budget_usd=100001),
            trip(destination=" 🌍 "),
            trip(destination="x" * 81),
            trip() | {"private-extra-field": "private-value"},
        ]
        for invalid in bad_trips:
            response = client.post(PATH, json=invalid, headers=valid_header)
            assert response.status_code == 422
            assert response.json()["code"] == "invalid_input"
            assert response.json()["fields"]
            assert_budget_error_contract(response)
            for submitted in (
                "private-extra-field",
                "private-value",
                "🌍",
                "x" * 81,
                ORIGIN,
            ):
                assert submitted not in response.text
        assert client.post(PATH, content=b"invalid", headers=valid_header).status_code == 422
        for destination in ("x", "x" * 81):
            response = client.post(PATH, json=trip(destination=destination), headers=valid_header)
            assert response.status_code == 422
            assert [issue["field"] for issue in response.json()["fields"]] == ["destination"]
    assert fake.calls == 0
    for table in ("estimate_usage", "estimate_inflight", "estimate_spend", "estimate_reservation"):
        assert asyncio.run(fetch_value(database, f"SELECT count(*) FROM {table}")) == 0


def test_database_connection_failure(
    configured: None,
    private_key: rsa.RSAPrivateKey,
    monkeypatch: pytest.MonkeyPatch,
    log_lines: LogLines,
) -> None:
    provider = CountingProvider()
    app.dependency_overrides[get_provider] = lambda: provider
    with socket.socket() as closed_port:
        # Keep the port reserved without listening so connections are refused.
        closed_port.bind(("127.0.0.1", 0))
        port = closed_port.getsockname()[1]
        monkeypatch.setenv("DATABASE_URL", f"postgresql://127.0.0.1:{port}/khondi_test")
        with TestClient(app, raise_server_exceptions=False) as client:
            response = client.post(PATH, json=trip(), headers=bearer(private_key))

    assert response.status_code == 503, response.text
    assert response.json() == {
        "code": "provider_unavailable",
        "message": "Estimates are temporarily unavailable.",
        "reason": "unavailable",
    }
    assert provider.calls == 0
    request_logs = [row for row in log_lines() if row["message"] == "estimate.request"]
    assert len(request_logs) == 1
    assert request_logs[0]["outcome"] == "provider_unavailable"
    assert request_logs[0]["trace_id"]


@pytest.mark.integration
def test_fixture_totals_and_telemetry(
    database: str,
    private_key: rsa.RSAPrivateKey,
    monkeypatch: pytest.MonkeyPatch,
    log_lines: LogLines,
) -> None:
    key = "test-hmac-config"
    monkeypatch.setenv("ACCOUNT_LOG_HASH_KEY", key)
    header = bearer(private_key)
    with TestClient(app) as client:
        for budget, status in [(2500, "over"), (3000, "on"), (3500, "under")]:
            response = client.post(
                PATH, json=trip(start_in=DISTANT, budget_usd=budget), headers=header
            )
            assert response.status_code == 200, response.text
            body = response.json()
            assert UUID(body["estimate_id"]).version == 4
            assert body["currency"] == "USD"
            assert body["budget_cents"] == budget * 100
            (option,) = body["options"]
            assert datetime.fromisoformat(option["generated_at"]).utcoffset() == timedelta(0)
            assert option["destination"] == "Tokyo" and option["summary"]
            assert option["label"] == "AI estimate. Not a quote, a booking or a live price."
            assert {line["category"]: line["amount_cents"] for line in option["lines"]} == {
                "Flights": 90000,
                "Lodging": 105000,
                "Food": 45000,
                "Local transport": 25000,
                "Activities": 35000,
                "Other": 0,
            }
            assert option["total_cents"] == 300000
            assert option["difference_cents"] == budget * 100 - 300000
            assert option["status"] == status
            for line in option["lines"]:
                assert line["explanation"]
                assert 1 <= len(line["breakdown"]) <= 6
                assert (
                    sum(item["amount_cents"] for item in line["breakdown"]) == line["amount_cents"]
                )
    request_logs = [row for row in log_lines() if row["message"] == "estimate.request"]
    assert len(request_logs) == 3
    latest = request_logs[-1]
    expected_hash = hmac.digest(key.encode(), SUBJECT.encode(), "sha256").hex()
    assert latest["account"] == expected_hash
    assert latest["estimate_id"] == body["estimate_id"]
    assert latest["outcome"] == "ok"
    assert latest["model"] == "fixture"
    assert latest["prompt_version"] == "estimate-v4"
    assert latest["input_tokens"] == 250
    assert latest["output_tokens"] == 350
    assert latest["cost_microdollars"] == 0
    assert "latency_ms" in latest and latest["trace_id"]
    serialized = json.dumps(latest)
    start_date = str(trip(start_in=DISTANT)["start_date"])
    for private in (SUBJECT, ORIGIN, "Tokyo", header["Authorization"], start_date):
        assert private not in serialized
    assert not ({"body", "response", "budget", "adults", "children"} & latest.keys())


@pytest.mark.integration
def test_anywhere_options_are_ranked_and_count_as_one_estimate(
    database: str, private_key: rsa.RSAPrivateKey
) -> None:
    fake = CountingProvider()
    app.dependency_overrides[get_provider] = lambda: fake
    header = bearer(private_key)
    trips = [trip(destination=""), trip(destination=" Anywhere "), trip()]
    del trips[2]["destination"]
    with TestClient(app) as client:
        for payload in trips:
            response = client.post(PATH, json=payload, headers=header)
            assert response.status_code == 200, response.text
            body = response.json()
            options = body["options"]
            totals = [option["total_cents"] for option in options]
            assert totals == [280000, 290000, 300000, 305000, 320000]
            assert len({option["destination"] for option in options}) == 5
            for option in options:
                assert option["summary"]
                assert option["difference_cents"] == body["budget_cents"] - option["total_cents"]
                assert (
                    sum(line["amount_cents"] for line in option["lines"]) == option["total_cents"]
                )
                assert all(
                    sum(item["amount_cents"] for item in line["breakdown"]) == line["amount_cents"]
                    for line in option["lines"]
                )
    assert fake.calls == len(trips)
    assert asyncio.run(fetch_value(database, "SELECT count FROM estimate_usage")) == len(trips)


@pytest.mark.integration
def test_daily_limit_and_retention(database: str, private_key: rsa.RSAPrivateKey) -> None:
    asyncio.run(admin(database, "INSERT INTO estimate_usage VALUES ('old', CURRENT_DATE - 31, 1)"))
    fake = CountingProvider()
    app.dependency_overrides[get_provider] = lambda: fake
    header = bearer(private_key)
    with TestClient(app) as client:
        for _ in range(20):
            assert client.post(PATH, json=trip(), headers=header).status_code == 200
        response = client.post(PATH, json=trip(), headers=header)
    midnight = (datetime.now(UTC) + timedelta(days=1)).replace(
        hour=0, minute=0, second=0, microsecond=0
    )
    assert response.status_code == 429
    assert response.json()["reason"] == "daily"
    assert_budget_error_contract(response)
    assert datetime.fromisoformat(response.json()["resets_at"]) == midnight
    assert fake.calls == 20
    assert asyncio.run(fetch_value(database, "SELECT sum(count) FROM estimate_usage")) == 20
    assert asyncio.run(fetch_value(database, "SELECT count(*) FROM estimate_usage")) == 1


@pytest.mark.integration
def test_inflight_lock_and_takeover(database: str, private_key: rsa.RSAPrivateKey) -> None:
    fake = GatedProvider(1)
    app.dependency_overrides[get_provider] = lambda: fake

    async def exercise() -> None:
        await admin(
            database,
            """
            INSERT INTO estimate_inflight VALUES ('test-subject', now() - interval '61 seconds')
        """,
        )
        async with (
            app.router.lifespan_context(app),
            AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client,
        ):
            header = bearer(private_key)
            first = asyncio.create_task(client.post(PATH, json=trip(), headers=header))
            try:
                await asyncio.wait_for(fake.started.wait(), timeout=5)
                second = await client.post(PATH, json=trip(), headers=header)
                assert second.status_code == 429
                assert second.json()["reason"] == "in_flight"
                assert_budget_error_contract(second)
            finally:
                fake.release.set()
                assert (await first).status_code == 200
        assert await fetch_value(database, "SELECT count(*) FROM estimate_inflight") == 0
        assert await fetch_value(database, "SELECT sum(count) FROM estimate_usage") == 1

    asyncio.run(exercise())
    assert fake.calls == 1


@pytest.mark.integration
def test_cancel_during_settlement(
    database: str, private_key: rsa.RSAPrivateKey, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("ESTIMATE_PRICE_INPUT_PER_MTOK_USD", "1")
    entered = asyncio.Event()
    release = asyncio.Event()

    async def delayed_settle(engine: AsyncEngine, month: date, identifier: UUID, cost: int) -> None:
        entered.set()
        await release.wait()
        await settle(engine, month, identifier, cost)

    monkeypatch.setattr("khondi_api.estimates.routes.settle", delayed_settle)

    async def exercise() -> None:
        async with (
            app.router.lifespan_context(app),
            AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client,
        ):
            task = asyncio.create_task(client.post(PATH, json=trip(), headers=bearer(private_key)))
            await asyncio.wait_for(entered.wait(), timeout=12)
            task.cancel()
            release.set()
            with pytest.raises(asyncio.CancelledError):
                await task
        assert await fetch_value(database, "SELECT spent_microdollars FROM estimate_spend") == 250
        assert await fetch_value(database, "SELECT reserved_microdollars FROM estimate_spend") == 0
        assert await fetch_value(database, "SELECT count(*) FROM estimate_inflight") == 0

    asyncio.run(exercise())


@pytest.mark.integration
def test_monthly_cap_and_expired_reservations(
    database: str,
    private_key: rsa.RSAPrivateKey,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("ESTIMATE_PRICE_INPUT_PER_MTOK_USD", "1")
    monkeypatch.setenv("ESTIMATE_PRICE_OUTPUT_PER_MTOK_USD", "1")
    monkeypatch.setenv("ESTIMATE_MONTHLY_CAP_USD", "0.108")
    fake = GatedProvider(2)
    app.dependency_overrides[get_provider] = lambda: fake
    month = datetime.now(UTC).date().replace(day=1)

    async def exercise() -> None:
        await admin(
            database,
            f"""
            INSERT INTO estimate_spend VALUES ('{month}', 0, 54000);
            INSERT INTO estimate_reservation VALUES (
                gen_random_uuid(), '{month}', 54000, now() - interval '11 minutes'
            );
        """,
        )
        async with (
            app.router.lifespan_context(app),
            AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client,
        ):
            requests = [
                asyncio.create_task(
                    client.post(
                        PATH, json=trip(destination=""), headers=bearer(private_key, f"s{i}")
                    )
                )
                for i in range(6)
            ]
            try:
                await asyncio.wait_for(fake.started.wait(), timeout=12)
                completed = asyncio.as_completed(requests, timeout=12)
                for _ in range(4):
                    response = await next(completed)
                    assert response.status_code == 503
                    assert response.json()["reason"] == "paused"
                    assert_budget_error_contract(response)
                assert (
                    await fetch_value(
                        database,
                        "SELECT spent_microdollars + reserved_microdollars FROM estimate_spend",
                    )
                    == 108000
                )
                assert await fetch_value(database, "SELECT count(*) FROM estimate_reservation") == 2
            finally:
                fake.release.set()
                responses = await asyncio.gather(*requests)
            assert sorted(response.status_code for response in responses) == [200, 200] + [503] * 4
        assert await fetch_value(database, "SELECT spent_microdollars FROM estimate_spend") == 55200
        assert await fetch_value(database, "SELECT reserved_microdollars FROM estimate_spend") == 0
        assert await fetch_value(database, "SELECT count(*) FROM estimate_reservation") == 0

    asyncio.run(exercise())
    assert fake.calls == 2


@pytest.mark.integration
def test_fixture_respects_configured_token_ceiling(
    database: str, private_key: rsa.RSAPrivateKey, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("ESTIMATE_MAX_OUTPUT_TOKENS", "1")
    monkeypatch.setenv("ESTIMATE_PRICE_OUTPUT_PER_MTOK_USD", "1")
    monkeypatch.setenv("ESTIMATE_MONTHLY_CAP_USD", "0.000002")
    with TestClient(app) as client:
        response = client.post(PATH, json=trip(), headers=bearer(private_key))
    assert response.status_code == 503
    assert response.json()["reason"] == "unavailable"
    assert asyncio.run(fetch_value(database, "SELECT spent_microdollars FROM estimate_spend")) == 0


@pytest.mark.integration
@pytest.mark.parametrize(
    ("scenario", "status", "code", "calls"),
    [
        ("retry", 200, None, 2),
        ("invalid_output", 502, "estimate_incomplete", 2),
        ("negative_line", 502, "estimate_incomplete", 2),
        ("above_ceiling", 502, "estimate_incomplete", 2),
        ("breakdown_mismatch", 502, "estimate_incomplete", 2),
        ("wrong_count", 502, "estimate_incomplete", 2),
        ("wrong_destination", 502, "estimate_incomplete", 2),
        ("rate_limited", 503, "provider_unavailable", 1),
        ("timeout", 503, "provider_unavailable", 1),
        ("unavailable", 503, "provider_unavailable", 1),
    ],
)
def test_provider_result_and_settlement(
    database: str,
    private_key: rsa.RSAPrivateKey,
    monkeypatch: pytest.MonkeyPatch,
    log_lines: LogLines,
    scenario: str,
    status: int,
    code: str | None,
    calls: int,
) -> None:
    monkeypatch.setenv("ESTIMATE_PRICE_INPUT_PER_MTOK_USD", "0.5")
    actual = asyncio.run(FixtureEstimateProvider().estimate(EstimateInput.model_validate(trip())))
    assert isinstance(actual, ProviderSuccess)
    (option,) = actual.estimate.options
    failure = ProviderFailure(kind="invalid_output", usage=actual.usage)
    match scenario:
        case "retry":
            results: tuple[ProviderResult, ...] = (failure, actual)
        case "invalid_output":
            results = (failure, failure)
        case "negative_line" | "above_ceiling":
            amount = Decimal("-0.01" if scenario == "negative_line" else "1000000.01")
            option.lines[0].amount_usd = amount
            option.lines[0].breakdown[0].amount_usd = amount
            option.lines[0].breakdown = option.lines[0].breakdown[:1]
            assert parse_provider_output(actual.estimate.model_dump_json()) is None
            results = (failure, failure)
        case "breakdown_mismatch":
            option.lines[0].breakdown[0].amount_usd -= Decimal("0.01")
            results = (actual, actual)
        case "wrong_count":
            results = (actual, actual)
        case "wrong_destination":
            option.destination = "Osaka"
            results = (actual, actual)
        case "rate_limited" | "timeout" | "unavailable":
            results = (ProviderFailure(kind=scenario, usage=actual.usage),)
        case _:
            raise AssertionError(scenario)
    fake = CountingProvider(*results)
    app.dependency_overrides[get_provider] = lambda: fake
    with TestClient(app) as client:
        response = client.post(
            PATH,
            json=trip(destination="" if scenario == "wrong_count" else "Tokyo"),
            headers=bearer(private_key),
        )
    assert response.status_code == status
    assert response.json().get("code") == code
    if code:
        assert_budget_error_contract(response)
    if status == 502:
        assert response.json()["message"] == "An estimate could not be completed."
    if status == 503:
        assert response.json()["reason"] == scenario
    assert fake.calls == calls
    assert (
        asyncio.run(fetch_value(database, "SELECT reserved_microdollars FROM estimate_spend")) == 0
    )
    assert (
        asyncio.run(fetch_value(database, "SELECT spent_microdollars FROM estimate_spend"))
        == 125 * calls
    )
    (logged,) = [row for row in log_lines() if row["message"] == "estimate.request"]
    assert "account" not in logged
    assert logged["outcome"] == (code or "ok")
    assert logged["input_tokens"] == 250 * calls
    assert logged["cost_microdollars"] == 125 * calls


@pytest.mark.integration
def test_estimate_migration_roundtrip(database: str) -> None:
    config = alembic_config()
    command.downgrade(config, "0001_baseline")
    for table in (
        "estimate_usage",
        "estimate_inflight",
        "estimate_spend",
        "estimate_reservation",
        "anywhere_claim",
    ):
        assert asyncio.run(fetch_value(database, f"SELECT to_regclass('{table}')")) is None
    command.upgrade(config, "head")
    assert asyncio.run(fetch_value(database, "SELECT version_num FROM alembic_version")) == (
        "0003_anywhere_claims"
    )
