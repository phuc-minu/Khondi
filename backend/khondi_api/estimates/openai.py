import logging
from time import perf_counter
from typing import Literal

from openai import (
    APIConnectionError,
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
from openai.types.shared_params import Reasoning
from opentelemetry import trace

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


def make_openai_client() -> AsyncOpenAI:
    # OPENAI_LOG=debug can expose the request body through the SDK logger.
    logging.getLogger("openai._base_client").setLevel(logging.WARNING)
    return AsyncOpenAI(base_url="https://api.openai.com/v1", timeout=20, max_retries=0)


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

        client = self._client
        if client.max_retries:
            client = client.with_options(max_retries=0)
        reasoning: Reasoning = {"effort": self._effort}
        try:
            raw = await client.responses.with_raw_response.create(
                model=self._model,
                instructions=SYSTEM_PROMPT,
                input=[{"role": "user", "content": message}],
                max_output_tokens=self._output_ceiling,
                text={
                    "format": {
                        "type": "json_schema",
                        "name": "estimate",
                        "strict": True,
                        "schema": _SCHEMA,
                    }
                },
                store=False,
                service_tier="default",
                reasoning=reasoning if self._model in _EFFORT_MODELS else omit,
            )
        except RateLimitError:
            return self._unreported("rate_limited", retryable=True)
        except APITimeoutError:
            return self._unreported("timeout")
        except (InternalServerError, APIConnectionError):
            return self._unreported("unavailable", retryable=True)
        except (
            AuthenticationError,
            PermissionDeniedError,
            NotFoundError,
            BadRequestError,
        ) as error:
            logger.error(type(error).__name__)
            return self._unreported("unavailable")

        response = raw.parse()
        usage = (
            ProviderUsage(
                model=response.model,
                prompt_version=PROMPT_VERSION,
                input_tokens=response.usage.input_tokens,
                output_tokens=response.usage.output_tokens,
                latency_ms=int((perf_counter() - started) * 1000),
            )
            if response.usage is not None
            else None
        )
        unreported = int(usage is None)
        refused = any(
            part.type == "refusal"
            for item in response.output
            if item.type == "message"
            for part in item.content
        )
        if refused or response.status == "failed":
            return ProviderFailure(
                kind="unavailable", usage=usage, unreported_attempts=unreported, refused=refused
            )
        if response.status == "completed" and usage is not None:
            if (estimate := parse_provider_output(response.output_text)) is not None:
                return ProviderSuccess(estimate=estimate, usage=usage)
        return ProviderFailure(kind="invalid_output", usage=usage, unreported_attempts=unreported)

    @staticmethod
    def _unreported(kind: FailureKind, *, retryable: bool = False) -> ProviderFailure:
        return ProviderFailure(kind=kind, usage=None, unreported_attempts=1, retryable=retryable)
