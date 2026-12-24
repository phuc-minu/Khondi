import logging
from asyncio import CancelledError
from collections.abc import AsyncIterator, Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from time import perf_counter
from uuid import UUID, uuid4

from khondi_api.estimates.prompt import PROMPT_VERSION

logger = logging.getLogger(__name__)


class EstimateError(Exception):
    def __init__(self, status: int, code: str, message: str, **details: object) -> None:
        super().__init__(code)
        self.status = status
        self.body = {"code": code, "message": message, **details}


@dataclass
class Attempt:
    id: UUID = field(default_factory=uuid4)
    model: str = "fixture"
    prompt_version: str = PROMPT_VERSION
    input_tokens: int = 0
    output_tokens: int = 0
    cost_microdollars: int = 0
    account: str | None = None
    attempts: int = 0


@contextmanager
def record_attempt(attempt: Attempt, *, include_identifiers: bool = True) -> Iterator[Attempt]:
    started = perf_counter()
    outcome: object = "internal_error"
    try:
        yield attempt
        outcome = "ok"
    except EstimateError as error:
        outcome = error.body["code"]
        raise
    except CancelledError:
        if not include_identifiers:
            outcome = "cancelled"
        raise
    finally:
        request_fields: dict[str, object] = {"attempts": attempt.attempts}
        if include_identifiers:
            request_fields = {"estimate_id": attempt.id}
            if attempt.account:
                request_fields["account"] = attempt.account
        logger.info(
            "estimate.request",
            extra={
                **request_fields,
                "outcome": outcome,
                "model": attempt.model,
                "prompt_version": attempt.prompt_version,
                "input_tokens": attempt.input_tokens,
                "output_tokens": attempt.output_tokens,
                "latency_ms": round((perf_counter() - started) * 1000),
                "cost_microdollars": attempt.cost_microdollars,
            },
        )


async def track_attempt() -> AsyncIterator[Attempt]:
    with record_attempt(Attempt()) as attempt:
        yield attempt
