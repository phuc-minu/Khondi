import json
import logging
from time import perf_counter
from typing import Literal

from anthropic import (
    APIConnectionError,
    APITimeoutError,
    AsyncAnthropic,
    AuthenticationError,
    BadRequestError,
    InternalServerError,
    NotFoundError,
    OverloadedError,
    PermissionDeniedError,
    RateLimitError,
    transform_schema,
)
from opentelemetry import trace

from khondi_api.estimates.prompt import PROMPT_VERSION, SYSTEM_PROMPT, output_schema, user_message
from khondi_api.estimates.provider import parse_provider_output
from khondi_api.estimates.schemas import (
    EstimateInput,
    FailureKind,
    ProviderFailure,
    ProviderResult,
    ProviderSuccess,
    ProviderUsage,
)

logger = logging.getLogger(__name__)
tracer = trace.get_tracer(__name__)

_SCHEMA = transform_schema(output_schema())
_FIXED_INPUT_BYTES = len(SYSTEM_PROMPT.encode()) + len(json.dumps(_SCHEMA).encode())
# Structured outputs add vendor-side instructions as well as message framing. The owner
# comparison reports peak input usage so QA can verify this allowance against billed usage.
_FRAMING_TOKENS = 1024
_MAX_ATTEMPTS = 2


def make_anthropic_client() -> AsyncAnthropic:
    return AsyncAnthropic(timeout=20, max_retries=_MAX_ATTEMPTS - 1)


class AnthropicEstimateProvider:
    """One logical estimate with a shared budget for SDK and invalid-output retries."""

    def __init__(
        self,
        client: AsyncAnthropic,
        model: str,
        effort: Literal["low", "medium", "high"],
        input_ceiling: int,
        output_ceiling: int,
    ) -> None:
        self._client = client
        self._model = model
        self._effort = effort
        self._input_ceiling = input_ceiling
        self._output_ceiling = output_ceiling
        self._remaining = _MAX_ATTEMPTS

    async def estimate(self, request: EstimateInput) -> ProviderResult:
        with tracer.start_as_current_span(
            "estimate.provider", record_exception=False, set_status_on_exception=False
        ) as span:
            started = perf_counter()
            result = await self._estimate(user_message(request), started)
            usage = result.usage
            outcome = "success"
            if isinstance(result, ProviderFailure):
                outcome = "refused" if result.refused else result.kind
            fields: dict[str, str | int] = {
                "model": usage.model if usage else self._model,
                "prompt_version": PROMPT_VERSION,
                "outcome": outcome,
                "input_tokens": usage.input_tokens if usage else 0,
                "output_tokens": usage.output_tokens if usage else 0,
                "latency_ms": usage.latency_ms if usage else int((perf_counter() - started) * 1000),
            }
            span.set_attributes(fields)
            logger.info("estimate.provider", extra=fields)
            return result

    async def _estimate(self, message: str, started: float) -> ProviderResult:
        if self._remaining == 0:
            return ProviderFailure(kind="invalid_output", usage=None)
        if _FIXED_INPUT_BYTES + len(message.encode()) + _FRAMING_TOKENS > self._input_ceiling:
            return ProviderFailure(kind="unavailable", usage=None)

        attempts = self._remaining
        client = self._client
        if attempts - 1 != client.max_retries:
            client = client.with_options(max_retries=attempts - 1)
        try:
            raw = await client.messages.with_raw_response.create(
                model=self._model,
                system=SYSTEM_PROMPT,
                messages=[{"role": "user", "content": message}],
                max_tokens=self._output_ceiling,
                output_config={
                    "effort": self._effort,
                    "format": {"type": "json_schema", "schema": _SCHEMA},
                },
            )
        except RateLimitError:
            return self._unreported("rate_limited")
        except APITimeoutError:
            return self._unreported("timeout")
        except (InternalServerError, OverloadedError, APIConnectionError):
            return self._unreported("unavailable")
        except (
            AuthenticationError,
            PermissionDeniedError,
            NotFoundError,
            BadRequestError,
        ) as error:
            logger.error(type(error).__name__)
            return self._unreported("unavailable")

        # The SDK attaches a retry count to its outgoing request. Missing or unknown
        # metadata consumes the entire reserved attempt budget.
        retries = (
            int(raw.http_request.headers.get("x-stainless-retry-count") != "0")
            if attempts > 1
            else 0
        )
        self._remaining -= 1 + retries
        response = raw.parse()
        usage = ProviderUsage(
            model=response.model,
            prompt_version=PROMPT_VERSION,
            input_tokens=response.usage.input_tokens
            + (response.usage.cache_creation_input_tokens or 0)
            + (response.usage.cache_read_input_tokens or 0),
            output_tokens=response.usage.output_tokens,
            latency_ms=int((perf_counter() - started) * 1000),
        )
        if response.stop_reason == "refusal":
            return ProviderFailure(
                kind="unavailable", usage=usage, unreported_attempts=retries, refused=True
            )
        if response.stop_reason == "end_turn":
            text = next((block.text for block in response.content if block.type == "text"), "")
            if (estimate := parse_provider_output(text)) is not None:
                return ProviderSuccess(estimate=estimate, usage=usage, unreported_attempts=retries)
        return ProviderFailure(kind="invalid_output", usage=usage, unreported_attempts=retries)

    def _unreported(self, kind: FailureKind) -> ProviderFailure:
        failure = ProviderFailure(kind=kind, usage=None, unreported_attempts=self._remaining)
        self._remaining = 0
        return failure
