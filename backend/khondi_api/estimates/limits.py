from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import UTC, date, datetime, time, timedelta

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from khondi_api.estimates.attempt import EstimateError


@asynccontextmanager
async def in_flight(engine: AsyncEngine, subject: str) -> AsyncIterator[None]:
    acquire = text("""
        INSERT INTO estimate_inflight VALUES (:subject, now())
        ON CONFLICT (subject) DO UPDATE SET started_at = EXCLUDED.started_at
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
            "DELETE FROM estimate_inflight WHERE subject = :subject AND started_at = :lease"
        )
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
