import logging
from time import perf_counter
from typing import Literal, NotRequired, TypedDict

from openai import (
    APIConnectionError,
    APIResponseValidationError,
    APIStatusError,
    APITimeoutError,
    AsyncOpenAI,
    AuthenticationError,
    BadRequestError,
    InternalServerError,
    NotFoundError,
    PermissionDeniedError,
    RateLimitError,
    omit,
)
from openai.types.responses import Response, ResponseInputParam, ResponseTextConfigParam
from openai.types.shared_params import Reasoning
from opentelemetry import trace
from pydantic import ValidationError

from khondi_api.estimates.prompt import (
    PROMPT_VERSION,
    SYSTEM_PROMPT,
    fixed_input_token_bound,
    output_schema,
    user_message,
)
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

_SCHEMA = output_schema()
_FIXED_INPUT_BOUND = fixed_input_token_bound(_SCHEMA)
_EFFORT_MODELS = frozenset({"gpt-6-luna", "gpt-6.1-terra", "gpt-6.2-sol", "gpt-6.3-astra"})


class StructuredRequest(TypedDict):
    model: str
    instructions: str
    input: ResponseInputParam
    max_output_tokens: int
    text: ResponseTextConfigParam
    reasoning: NotRequired[Reasoning]


def make_openai_client() -> AsyncOpenAI:
    # OPENAI_LOG=debug can expose the request body through the SDK logger.
    logging.getLogger("openai._base_client").setLevel(logging.WARNING)
    return AsyncOpenAI(base_url="https://api.openai.com/v1", timeout=20, max_retries=0)


def prepare_openai_responses(client: AsyncOpenAI) -> None:
    # Load the SDK's lazy resource before the first estimate's deadline starts.
    _ = client.responses.with_raw_response


class OpenAIEstimateProvider:
    """One wire attempt per call. The service owns retries and settlement."""

    def __init__(
        self,
        client: AsyncOpenAI,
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
        if _FIXED_INPUT_BOUND + len(message.encode()) > self._input_ceiling:
            return ProviderFailure(kind="unavailable", usage=None, preflight_denied=True)

        params: StructuredRequest = {
            "model": self._model,
            "instructions": SYSTEM_PROMPT,
            "input": [{"role": "user", "content": message}],
            "max_output_tokens": self._output_ceiling,
            "text": {
                "format": {
                    "type": "json_schema",
                    "name": "estimate",
                    "strict": True,
                    "schema": _SCHEMA,
                }
            },
        }
        if self._model in _EFFORT_MODELS:
            params["reasoning"] = {"effort": self._effort}
        result = await complete_json(self._client, params, PROMPT_VERSION, started)
        if isinstance(result, ProviderFailure):
            return result
        body, usage = result
        if (estimate := parse_provider_output(body)) is not None:
            return ProviderSuccess(estimate=estimate, usage=usage)
        return ProviderFailure(kind="invalid_output", usage=usage)


def _unreported(kind: FailureKind, *, retryable: bool = False) -> ProviderFailure:
    return ProviderFailure(kind=kind, usage=None, unreported_attempts=1, retryable=retryable)


async def complete_json(
    client: AsyncOpenAI,
    params: StructuredRequest,
    version: str,
    started: float,
    *,
    disable_cache: bool = False,
) -> tuple[str, ProviderUsage] | ProviderFailure:
    if client.max_retries:
        client = client.with_options(max_retries=0)
    # Explicit mode without breakpoints avoids cache-write premiums on Luna.
    try:
        raw = await client.responses.with_raw_response.create(
            **params,
            store=False,
            service_tier="default",
            prompt_cache_options={"mode": "explicit"} if disable_cache else omit,
        )
    except RateLimitError:
        return _unreported("rate_limited", retryable=True)
    except APITimeoutError:
        return _unreported("timeout")
    except (InternalServerError, APIConnectionError):
        return _unreported("unavailable", retryable=True)
    except (AuthenticationError, PermissionDeniedError, NotFoundError, BadRequestError) as error:
        logger.error(type(error).__name__)
        return _unreported("unavailable")
    except APIStatusError as error:
        return _unreported("timeout" if error.status_code == 408 else "unavailable")

    try:
        response = raw.parse()
    except (ValueError, APIResponseValidationError):
        return _unreported("invalid_output")
    if not isinstance(response, Response):
        return _unreported("invalid_output")
    try:
        usage = (
            ProviderUsage(
                model=response.model,
                prompt_version=version,
                input_tokens=response.usage.input_tokens,
                output_tokens=response.usage.output_tokens,
                latency_ms=int((perf_counter() - started) * 1000),
            )
            if response.usage is not None
            else None
        )
    except (AttributeError, ValidationError):
        return _unreported("invalid_output")
    unreported = int(usage is None)
    try:
        refused = any(
            part.type == "refusal"
            for item in response.output
            if item.type == "message"
            for part in item.content
        )
    except (AttributeError, TypeError):
        return ProviderFailure(kind="invalid_output", usage=usage, unreported_attempts=unreported)
    if refused or response.status == "failed":
        return ProviderFailure(
            kind="unavailable", usage=usage, unreported_attempts=unreported, refused=refused
        )
    if response.status == "completed" and usage is not None:
        return response.output_text, usage
    return ProviderFailure(kind="invalid_output", usage=usage, unreported_attempts=unreported)
