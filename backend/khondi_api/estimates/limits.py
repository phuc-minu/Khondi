from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import UTC, date, datetime, time, timedelta
from uuid import UUID

from anyio import CancelScope
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncConnection, AsyncEngine

from khondi_api.estimates.attempt import EstimateError


@asynccontextmanager
async def in_flight(engine: AsyncEngine, subject: str) -> AsyncIterator[None]:
    acquire = text("""
        INSERT INTO estimate_inflight (subject, slot, started_at) VALUES (:subject, 0, now())
        ON CONFLICT (subject, slot) DO UPDATE SET started_at = EXCLUDED.started_at
        WHERE estimate_inflight.started_at < now() - interval '60 seconds'
        RETURNING started_at
    """)
    async with engine.begin() as conn:
        lease = await conn.scalar(acquire, {"subject": subject})
    if lease is None:
        raise EstimateError(
            429, "limit_reached", "An estimate is already running.", reason="in_flight"
        )
    try:
        yield
    finally:
        # An expired request must not delete a newer request's lease.
        release = text(
            "DELETE FROM estimate_inflight "
            "WHERE subject = :subject AND slot = 0 AND started_at = :lease"
        )
        with CancelScope(shield=True):
            async with engine.begin() as conn:
                await conn.execute(release, {"subject": subject, "lease": lease})


async def count_request(engine: AsyncEngine, subject: str, day: date, limit: int) -> None:
    increment = text("""
        INSERT INTO estimate_usage VALUES (:subject, :day, 1)
        ON CONFLICT (subject, day) DO UPDATE SET count = estimate_usage.count + 1
        WHERE estimate_usage.count < :limit RETURNING count
    """)
    prune = text("DELETE FROM estimate_usage WHERE day < :cutoff")
    async with engine.begin() as conn:
        await conn.execute(prune, {"cutoff": day - timedelta(days=30)})
        count = await conn.scalar(increment, {"subject": subject, "day": day, "limit": limit})
    if count is None:
        reset = datetime.combine(day + timedelta(days=1), time.min, tzinfo=UTC)
        raise EstimateError(
            429,
            "limit_reached",
            "The daily estimate limit was reached.",
            reason="daily",
            resets_at=reset.isoformat(),
        )


async def lock_month(conn: AsyncConnection, month: date) -> None:
    # Admission and settlement take the month lock before touching any reservations.
    await conn.execute(
        text("SELECT month FROM estimate_spend WHERE month = :month FOR UPDATE"), {"month": month}
    )


async def prepare_month(conn: AsyncConnection, month: date) -> None:
    ensure_month = text("INSERT INTO estimate_spend (month) VALUES (:month) ON CONFLICT DO NOTHING")
    charge_expired = text("""
        WITH expired AS (
            DELETE FROM estimate_reservation
            WHERE month = :month AND created_at < now() - interval '10 minutes'
            RETURNING amount_microdollars
        )
        UPDATE estimate_spend
        SET spent_microdollars = spent_microdollars +
            COALESCE((SELECT sum(amount_microdollars) FROM expired), 0),
            reserved_microdollars = reserved_microdollars -
            COALESCE((SELECT sum(amount_microdollars) FROM expired), 0)
        WHERE month = :month
    """)
    await conn.execute(ensure_month, {"month": month})
    await lock_month(conn, month)
    await conn.execute(charge_expired, {"month": month})


async def admit_reservation(
    conn: AsyncConnection, month: date, identifier: UUID, maximum: int, cap: int
) -> bool:
    params = {"month": month, "id": identifier, "maximum": maximum, "cap": cap}
    admit = text("""
        UPDATE estimate_spend SET reserved_microdollars = reserved_microdollars + :maximum
        WHERE month = :month AND spent_microdollars + reserved_microdollars + :maximum <= :cap
        RETURNING month
    """)
    remember = text("INSERT INTO estimate_reservation VALUES (:id, :month, :maximum, now())")
    if await conn.scalar(admit, params) is None:
        return False
    await conn.execute(remember, params)
    return True


def paused() -> EstimateError:
    return EstimateError(503, "provider_unavailable", "Estimates are paused.", reason="paused")


async def reserve(
    engine: AsyncEngine, month: date, identifier: UUID, maximum: int, cap: int
) -> None:
    async with engine.begin() as conn:
        await prepare_month(conn, month)
        admitted = await admit_reservation(conn, month, identifier, maximum, cap)
    if not admitted:
        raise paused()


async def settle(engine: AsyncEngine, month: date, identifier: UUID, cost: int) -> None:
    account_cost = text("""
        WITH settled AS (
            DELETE FROM estimate_reservation WHERE id = :id RETURNING amount_microdollars
        )
        UPDATE estimate_spend SET
            reserved_microdollars = reserved_microdollars - settled.amount_microdollars,
            spent_microdollars = spent_microdollars + :cost
        FROM settled WHERE month = :month
    """)
    async with engine.begin() as conn:
        await lock_month(conn, month)
        await conn.execute(account_cost, {"month": month, "id": identifier, "cost": cost})
