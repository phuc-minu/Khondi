import logging
from importlib.resources import files

from opentelemetry import trace

from khondi_api.estimates.prompt import PROMPT_VERSION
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

_TRANSPORT_FAILURES: dict[str, FailureKind] = {
    "Fixture timeout": "timeout",
    "Fixture rate limit": "rate_limited",
    "Fixture unavailable": "unavailable",
}
_RESPONSE_FILES = {
    "Fixture malformed": "malformed.json",
    "Fixture bad schema": "bad-schema.json",
}
_INPUT_TOKENS = 250
_OUTPUT_TOKENS = 350


class FixtureEstimateProvider:
    def __init__(
        self, input_ceiling: int = _INPUT_TOKENS, output_ceiling: int = _OUTPUT_TOKENS
    ) -> None:
        self._within_ceiling = input_ceiling >= _INPUT_TOKENS and output_ceiling >= _OUTPUT_TOKENS

    async def estimate(self, request: EstimateInput) -> ProviderResult:
        with tracer.start_as_current_span(
            "estimate.provider", record_exception=False, set_status_on_exception=False
        ) as span:
            result = self._replay(request.origin)
            usage = result.usage
            fields: dict[str, str | int] = {
                "model": "fixture",
                "prompt_version": PROMPT_VERSION,
                "outcome": result.kind if isinstance(result, ProviderFailure) else "success",
                "input_tokens": usage.input_tokens if usage else 0,
                "output_tokens": usage.output_tokens if usage else 0,
                "latency_ms": usage.latency_ms if usage else 0,
            }
            span.set_attributes(fields)
            logger.info("estimate.provider", extra=fields)
            return result

    def _replay(self, origin: str) -> ProviderResult:
        if not self._within_ceiling:
            return ProviderFailure(kind="unavailable", usage=None)
        failure = _TRANSPORT_FAILURES.get(origin)
        if failure is not None:
            return ProviderFailure(kind=failure, usage=None)

        filename = _RESPONSE_FILES.get(origin, "illustrative.json")
        raw = files(__package__).joinpath("fixtures", filename).read_text(encoding="utf-8")
        usage = ProviderUsage(
            model="fixture",
            prompt_version=PROMPT_VERSION,
            input_tokens=_INPUT_TOKENS,
            output_tokens=_OUTPUT_TOKENS,
            latency_ms=0,
        )
        estimate = parse_provider_output(raw)
        if estimate is None:
            return ProviderFailure(kind="invalid_output", usage=usage)
        return ProviderSuccess(estimate=estimate, usage=usage)
