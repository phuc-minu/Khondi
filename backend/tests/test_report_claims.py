import asyncio
from datetime import timedelta
from uuid import uuid4

import pytest
from alembic import command
from conftest import admin, fetch_value
from pydantic import PostgresDsn

from khondi_api.db import make_engine
from khondi_api.estimates.attempt import EstimateError
from khondi_api.estimates.claims import DetailClaim, report_time
from khondi_api.estimates.limits import settle
from khondi_api.migrate import alembic_config

pytestmark = pytest.mark.integration


@pytest.fixture
def claim_database(fresh_database: str, monkeypatch: pytest.MonkeyPatch) -> str:
    monkeypatch.setenv("MIGRATIONS_DATABASE_URL", fresh_database)
    command.upgrade(alembic_config(), "head")
    return fresh_database


def test_atomic_concurrent_claims(claim_database: str) -> None:
    async def run() -> None:
        engine = make_engine(PostgresDsn(claim_database))
        try:
            now = await report_time(engine)
            month = now.date().replace(day=1)
            report = uuid4()
            expiry = now + timedelta(minutes=30)
            first, duplicate, second, third = [
                DetailClaim(engine, "test-subject", report, index, expiry) for index in (0, 0, 1, 2)
            ]

            async def open_detail(claim: DetailClaim, cap: int = 100) -> str:
                try:
                    await claim.reserve(month, uuid4(), 10, cap)
                except EstimateError as error:
                    return str(error.body["code"])
                return "admitted"

            competing = await asyncio.gather(open_detail(first), open_detail(duplicate))
            assert sorted(competing) == ["admitted", "detail_in_progress"]
            assert await open_detail(second) == "admitted"
            assert await open_detail(third) == "limit_reached"
            assert (
                await fetch_value(claim_database, "SELECT sum(attempts) FROM anywhere_claim") == 2
            )
            assert (
                await fetch_value(claim_database, "SELECT count(*) FROM estimate_reservation") == 2
            )

            winner = first if competing[0] == "admitted" else duplicate
            await winner.release()
            assert await open_detail(third, cap=20) == "provider_unavailable"
            assert (
                await fetch_value(claim_database, "SELECT sum(attempts) FROM anywhere_claim") == 2
            )
            assert await fetch_value(claim_database, "SELECT count(*) FROM estimate_inflight") == 1
            assert await open_detail(third) == "admitted"

            # Advance the stored lease times without changing the token's expiry.
            await admin(
                claim_database,
                "UPDATE anywhere_claim SET lease_expires_at = now() - '1 second'::interval",
            )
            await admin(
                claim_database,
                "UPDATE estimate_inflight SET started_at = now() - '61 seconds'::interval",
            )
            takeover = DetailClaim(engine, "test-subject", report, 1, expiry)
            assert await open_detail(takeover) == "admitted"
            await second.release()
            await third.release()
            assert (
                await fetch_value(
                    claim_database,
                    """
                SELECT count(*) FROM estimate_inflight
                WHERE started_at > now() - interval '60 seconds'
            """,
                )
                == 1
            )
            replay = DetailClaim(engine, "test-subject", report, 1, expiry)
            assert await open_detail(replay) == "detail_in_progress"
            assert await open_detail(takeover) == "detail_exhausted"
            await takeover.release()
            assert await open_detail(replay) == "detail_exhausted"
        finally:
            await engine.dispose()

    asyncio.run(run())


def test_report_claim_pruning_and_retry(claim_database: str) -> None:
    async def run() -> None:
        engine = make_engine(PostgresDsn(claim_database))
        try:
            now = await report_time(engine)
            month = now.date().replace(day=1)
            report = uuid4()
            await admin(
                claim_database,
                """INSERT INTO anywhere_claim (report_id, option_index, attempts, expires_at) VALUES
                    (gen_random_uuid(), 0, 1, now() - interval '6 minutes'),
                    (gen_random_uuid(), 0, 1, now() - interval '4 minutes')""",
            )
            for index in range(5):
                claim = DetailClaim(
                    engine, "test-subject", report, index, now + timedelta(minutes=30)
                )
                for _ in range(2):
                    reservation = uuid4()
                    await claim.reserve(month, reservation, 10, 100)
                    await settle(engine, month, reservation, 1)
                await claim.release()
                with pytest.raises(EstimateError, match="detail_exhausted"):
                    await claim.reserve(month, uuid4(), 10, 100)
            assert (
                await fetch_value(claim_database, "SELECT sum(attempts) FROM anywhere_claim") == 11
            )
            assert (
                await fetch_value(claim_database, "SELECT spent_microdollars FROM estimate_spend")
                == 10
            )
        finally:
            await engine.dispose()

    asyncio.run(run())


def test_claim_migration_preserves_slot_zero(claim_database: str) -> None:
    config = alembic_config()
    command.downgrade(config, "0002_estimate_limits")
    asyncio.run(admin(claim_database, "INSERT INTO estimate_inflight VALUES ('slot-zero', now())"))
    command.upgrade(config, "head")
    assert asyncio.run(fetch_value(claim_database, "SELECT slot FROM estimate_inflight")) == 0
    asyncio.run(
        admin(claim_database, "INSERT INTO estimate_inflight VALUES ('slot-zero', now(), 1)")
    )
    command.downgrade(config, "0002_estimate_limits")
    assert asyncio.run(fetch_value(claim_database, "SELECT count(*) FROM estimate_inflight")) == 1
    assert asyncio.run(fetch_value(claim_database, "SELECT to_regclass('anywhere_claim')")) is None
