from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from uuid import UUID, uuid4

from anyio import CancelScope
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncConnection, AsyncEngine

from khondi_api.estimates.attempt import EstimateError
from khondi_api.estimates.limits import admit_reservation, paused, prepare_month
from khondi_api.estimates.report_token import invalid_report

_CLAIM = text("""
    INSERT INTO anywhere_claim
        (report_id, option_index, lease, lease_expires_at, attempts, expires_at)
    SELECT :report, :option, :lease, clock_timestamp() + interval '60 seconds', 1, :expiry
    WHERE :expiry > clock_timestamp()
    ON CONFLICT (report_id, option_index) DO UPDATE SET
        lease = EXCLUDED.lease, lease_expires_at = EXCLUDED.lease_expires_at,
        attempts = anywhere_claim.attempts + 1
    WHERE anywhere_claim.attempts < 2 AND anywhere_claim.expires_at > clock_timestamp()
        AND (anywhere_claim.lease_expires_at IS NULL
            OR anywhere_claim.lease_expires_at <= clock_timestamp())
    RETURNING lease_expires_at
""")
_RETRY = text("""
    UPDATE anywhere_claim SET attempts = attempts + 1
    WHERE report_id = :report AND option_index = :option AND lease = :lease
        AND attempts < 2 AND lease_expires_at > clock_timestamp() AND expires_at > clock_timestamp()
    RETURNING lease_expires_at
""")
_SLOT = text("""
    INSERT INTO estimate_inflight (subject, slot, started_at) VALUES (:subject, :slot, :started_at)
    ON CONFLICT (subject, slot) DO UPDATE SET started_at = EXCLUDED.started_at
    WHERE estimate_inflight.started_at <= clock_timestamp() - interval '60 seconds'
    RETURNING slot
""")


async def report_time(engine: AsyncEngine) -> datetime:
    async with engine.connect() as conn:
        now = await conn.scalar(text("SELECT clock_timestamp()"))
    assert isinstance(now, datetime)
    return now


@dataclass
class DetailClaim:
    engine: AsyncEngine
    subject: str
    report_id: UUID
    option_index: int
    expires_at: datetime
    _held: tuple[UUID, int, datetime] | None = field(init=False, default=None)

    async def reserve(self, month: date, identifier: UUID, maximum: int, cap: int) -> None:
        denied = None
        async with self.engine.begin() as conn:
            await prepare_month(conn, month)
            await conn.execute(
                text("""
                DELETE FROM anywhere_claim
                WHERE expires_at < clock_timestamp() - interval '5 minutes'
            """)
            )
            # Keep stale accounting committed even when this attempt cannot be admitted.
            try:
                async with conn.begin_nested():
                    held = await self._acquire(conn)
                    if not await admit_reservation(conn, month, identifier, maximum, cap):
                        raise paused()
            except EstimateError as error:
                denied = error
        if denied is not None:
            raise denied
        self._held = held

    async def _acquire(self, conn: AsyncConnection) -> tuple[UUID, int, datetime]:
        lease = self._held[0] if self._held is not None else uuid4()
        key = {"report": self.report_id, "option": self.option_index}
        params = {**key, "lease": lease, "expiry": self.expires_at}
        deadline = await conn.scalar(_CLAIM if self._held is None else _RETRY, params)
        if deadline is None:
            expired = await conn.scalar(text("SELECT :expiry <= clock_timestamp()"), params)
            if expired:
                raise invalid_report()
            row = (
                await conn.execute(
                    text("""
                SELECT lease, lease_expires_at > clock_timestamp() AS busy
                FROM anywhere_claim WHERE report_id = :report AND option_index = :option
            """),
                    key,
                )
            ).one_or_none()
            if row is not None and row.busy and row.lease != lease:
                raise EstimateError(409, "detail_in_progress", "This detail is already running.")
            raise EstimateError(409, "detail_exhausted", "Start a new Anywhere search.")
        if self._held is not None:
            return self._held
        assert isinstance(deadline, datetime)
        started = deadline - timedelta(seconds=60)
        for slot in (1, 2):
            if await conn.scalar(
                _SLOT, {"subject": self.subject, "slot": slot, "started_at": started}
            ):
                return lease, slot, started
        raise EstimateError(
            429, "limit_reached", "Two details are already running.", reason="in_flight"
        )

    async def release(self, *, unstarted: bool = False) -> None:
        if self._held is None:
            return
        lease, slot, started = self._held
        key = {"report": self.report_id, "option": self.option_index, "lease": lease}
        with CancelScope(shield=True):
            async with self.engine.begin() as conn:
                if unstarted:
                    await conn.execute(
                        text("""
                            DELETE FROM anywhere_claim WHERE report_id = :report
                            AND option_index = :option AND lease = :lease AND attempts = 1
                        """),
                        key,
                    )
                await conn.execute(
                    text("""
                    UPDATE anywhere_claim SET lease = NULL, lease_expires_at = NULL,
                        attempts = attempts - :undo_attempt
                    WHERE report_id = :report AND option_index = :option AND lease = :lease
                """),
                    {**key, "undo_attempt": int(unstarted)},
                )
                await conn.execute(
                    text("""
                    DELETE FROM estimate_inflight
                    WHERE subject = :subject AND slot = :slot AND started_at = :started
                """),
                    {"subject": self.subject, "slot": slot, "started": started},
                )
        self._held = None
