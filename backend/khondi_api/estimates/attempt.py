import logging
from collections.abc import AsyncIterator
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


async def track_attempt() -> AsyncIterator[Attempt]:
    attempt = Attempt()
    started = perf_counter()
    outcome: object = "internal_error"
    try:
        yield attempt
        outcome = "ok"
    except EstimateError as error:
        outcome = error.body["code"]
        raise
    finally:
        logger.info(
            "estimate.request",
            extra={
                "estimate_id": attempt.id,
                "outcome": outcome,
                "model": attempt.model,
                "prompt_version": attempt.prompt_version,
                "input_tokens": attempt.input_tokens,
                "output_tokens": attempt.output_tokens,
                "latency_ms": round((perf_counter() - started) * 1000),
                "cost_microdollars": attempt.cost_microdollars,
                **({"account": attempt.account} if attempt.account else {}),
            },
        )
