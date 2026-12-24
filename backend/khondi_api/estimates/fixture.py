import logging
from decimal import Decimal
from importlib.resources import files

from opentelemetry import trace

from khondi_api.estimates.prompt import PROMPT_VERSION
from khondi_api.estimates.provider import parse_provider_output
from khondi_api.estimates.schemas import (
    EstimateInput,
    FailureKind,
    ProviderBreakdownItem,
    ProviderEstimate,
    ProviderFailure,
    ProviderOption,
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
_ALTERNATIVES = (
    (
        "Montréal, Canada",
        150,
        "A smaller allowance for paid activities keeps the sample cost down.",
    ),
    (
        "Mexico City, Mexico",
        250,
        "The sample sets aside a modest allowance for tours and admissions.",
    ),
    ("San José, Costa Rica", 400, "The sample leaves room for a guided activity and admissions."),
    ("Lisbon, Portugal", 550, "The sample pairs a larger activity allowance with shared lodging."),
)


class FixtureEstimateProvider:
    def __init__(
        self, input_ceiling: int = _INPUT_TOKENS, output_ceiling: int = _OUTPUT_TOKENS
    ) -> None:
        self._within_ceiling = input_ceiling >= _INPUT_TOKENS and output_ceiling >= _OUTPUT_TOKENS

    async def estimate(self, request: EstimateInput) -> ProviderResult:
        with tracer.start_as_current_span(
            "estimate.provider", record_exception=False, set_status_on_exception=False
        ) as span:
            result = self._replay(request)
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

    def _replay(self, request: EstimateInput) -> ProviderResult:
        if not self._within_ceiling:
            return ProviderFailure(kind="unavailable", usage=None)
        failure = _TRANSPORT_FAILURES.get(request.origin)
        if failure is not None:
            return ProviderFailure(kind=failure, usage=None)

        filename = _RESPONSE_FILES.get(request.origin, "illustrative.json")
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
        (sample,) = estimate.options
        options = (
            [sample.model_copy(update={"destination": request.destination})]
            if request.destination is not None
            else [sample, *(_alternative(sample, *details) for details in _ALTERNATIVES)]
        )
        return ProviderSuccess(estimate=ProviderEstimate(options=options), usage=usage)


def _alternative(
    sample: ProviderOption, destination: str, cost: int, summary: str
) -> ProviderOption:
    amount = Decimal(cost)
    lines = [
        line.model_copy(
            update={
                "amount_usd": amount,
                "breakdown": [
                    ProviderBreakdownItem(label="Tour and admissions", amount_usd=amount)
                ],
            }
        )
        if line.category == "Activities"
        else line
        for line in sample.lines
    ]
    return ProviderOption(
        destination=destination,
        summary=summary,
        lines=lines,
        assumptions=sample.assumptions,
        not_included=sample.not_included,
    )
