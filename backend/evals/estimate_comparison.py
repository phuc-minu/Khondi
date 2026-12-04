import asyncio
import sys
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from decimal import Decimal, InvalidOperation
from math import ceil
from pathlib import Path
from time import perf_counter
from typing import Literal

from pydantic import BaseModel, ConfigDict

from khondi_api.estimates.anthropic import AnthropicEstimateProvider, make_anthropic_client
from khondi_api.estimates.schemas import (
    Category,
    EstimateInput,
    ProviderFailure,
    ProviderResult,
    ProviderSuccess,
)
from khondi_api.settings import get_settings

MODELS = ("claude-haiku-5-5", "claude-sonnet-5-5", "claude-opus-5-5")
_MICROS_PER_DOLLAR = 1_000_000
_CAP = 5 * _MICROS_PER_DOLLAR
_PRICING_PAGE = "https://platform.claude.com/docs/en/about-claude/pricing"

Distance = Literal["local", "regional", "domestic", "remote"]
Band = tuple[Decimal, Decimal]
Runner = Callable[[str, "ComparisonCase"], Awaitable[list[ProviderResult]]]


class ComparisonCase(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    trip: EstimateInput
    distance: Distance
    legitimate: bool = True


class ComparisonSuite(BaseModel):
    model_config = ConfigDict(extra="forbid")

    cases: list[ComparisonCase]
    flights: dict[Distance, Band]
    daily: dict[Category, Band]


@dataclass(frozen=True)
class Prices:
    input_per_million: Decimal
    output_per_million: Decimal

    def cost(self, input_tokens: int, output_tokens: int) -> Decimal:
        return input_tokens * self.input_per_million + output_tokens * self.output_per_million


@dataclass
class Candidate:
    model: str
    valid: int = 0
    lines: int = 0
    plausible: int = 0
    refusals: int = 0
    legitimate_refusals: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    peak_input: int = 0
    observed_cost: Decimal = Decimal(0)
    accounted_cost: Decimal = Decimal(0)
    latencies: list[int] = field(default_factory=list)


def load_suite() -> ComparisonSuite:
    return ComparisonSuite.model_validate_json(
        Path(__file__).with_name("estimate_cases.json").read_text(encoding="utf-8")
    )


def choose_model(candidates: list[Candidate], case_count: int) -> str | None:
    cheapest = min(
        (
            candidate
            for candidate in candidates
            if candidate.valid == case_count
            and candidate.legitimate_refusals == 0
            and candidate.lines > 0
            and candidate.plausible * 100 >= candidate.lines * 95
        ),
        key=lambda candidate: (candidate.accounted_cost, candidate.observed_cost, candidate.model),
        default=None,
    )
    return cheapest.model if cheapest else None


def _plausible(suite: ComparisonSuite, case: ComparisonCase, result: ProviderSuccess) -> int:
    party = case.trip.adults + case.trip.children
    nights = (case.trip.end_date - case.trip.start_date).days
    scales = {"Lodging": ((party + 1) // 2) * nights}
    plausible = 0
    for line in result.estimate.lines:
        if line.category == "Flights":
            low, high = suite.flights[case.distance]
            scale = party
        else:
            low, high = suite.daily[line.category]
            scale = scales.get(line.category, party * (nights + 1))
        plausible += low * scale <= line.amount_usd <= high * scale
    return plausible


async def compare(
    suite: ComparisonSuite,
    prices: dict[str, Prices],
    input_ceiling: int,
    output_ceiling: int,
    run_case: Runner,
) -> tuple[list[Candidate], bool]:
    candidates = [Candidate(model) for model in MODELS]
    spent = Decimal(0)
    for candidate in candidates:
        rates = prices[candidate.model]
        call_ceiling = rates.cost(input_ceiling, output_ceiling)
        for case in suite.cases:
            if spent + 2 * call_ceiling > _CAP:
                return candidates, True
            started = perf_counter()
            results = await run_case(candidate.model, case)
            candidate.latencies.append(int((perf_counter() - started) * 1000))
            for result in results:
                cost = Decimal(0)
                if usage := result.usage:
                    candidate.input_tokens += usage.input_tokens
                    candidate.output_tokens += usage.output_tokens
                    candidate.peak_input = max(candidate.peak_input, usage.input_tokens)
                    cost = rates.cost(usage.input_tokens, usage.output_tokens)
                candidate.observed_cost += cost
                accounted = cost + result.unreported_attempts * call_ceiling
                candidate.accounted_cost += accounted
                spent += accounted

            final = results[-1]
            if isinstance(final, ProviderSuccess):
                candidate.valid += 1
                candidate.lines += len(final.estimate.lines)
                candidate.plausible += _plausible(suite, case, final)
            elif final.refused:
                candidate.refusals += 1
                candidate.legitimate_refusals += case.legitimate
    return candidates, False


def _percentile(values: list[int], percentile: float) -> str:
    return str(sorted(values)[ceil(len(values) * percentile) - 1]) if values else "—"


def _report(
    candidates: list[Candidate],
    prices: dict[str, Prices],
    case_count: int,
    input_ceiling: int,
    stopped: bool,
) -> str:
    selected = choose_model(candidates, case_count)
    report = [
        "# Claude estimate model comparison",
        "",
        f"Run date (UTC) {datetime.now(UTC).date()}. Effort low.",
        f"Operator-entered rates from [Anthropic pricing]({_PRICING_PAGE}).",
        f"Configured input ceiling {input_ceiling} tokens per attempt.",
        "",
        "| Model | USD/M input · output | Cases run | Schema valid | In band | Refusals "
        "| Legitimate refusals | p50 ms | p95 ms | Input tokens | Peak input | Output tokens "
        "| Reported usage cost | Cost including unreported attempts |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: "
        "| ---: | ---: |",
    ]
    for candidate in candidates:
        rates = prices[candidate.model]
        done = len(candidate.latencies)
        valid = f"{candidate.valid}/{done}" if done else "—"
        plausible = f"{candidate.plausible / candidate.lines:.1%}" if candidate.lines else "—"
        report.append(
            f"| {candidate.model} | {rates.input_per_million} · {rates.output_per_million} "
            f"| {done}/{case_count} | {valid} | {plausible} | {candidate.refusals} "
            f"| {candidate.legitimate_refusals} | {_percentile(candidate.latencies, 0.50)} "
            f"| {_percentile(candidate.latencies, 0.95)} | {candidate.input_tokens} "
            f"| {candidate.peak_input} | {candidate.output_tokens} "
            f"| ${candidate.observed_cost / _MICROS_PER_DOLLAR:.6f} "
            f"| ${candidate.accounted_cost / _MICROS_PER_DOLLAR:.6f} |"
        )
    report.extend(["", f"Selected **{selected}**." if selected else "No model qualified."])
    if stopped:
        report.append("Stopped before the next case could exceed the $5.00 cap.")
    return "\n".join(report) + "\n"


def _read_price(model: str, direction: str) -> Decimal:
    sys.stderr.write(f"{model} {direction} price in USD per million tokens: ")
    try:
        value = Decimal(input())
    except (EOFError, InvalidOperation):
        raise SystemExit(
            "Enter a positive dollar price for every model and token direction."
        ) from None
    if not value.is_finite() or value <= 0:
        raise SystemExit("Enter a positive dollar price for every model and token direction.")
    return value


async def main() -> None:
    settings = get_settings()
    input_ceiling = settings.ESTIMATE_MAX_INPUT_TOKENS
    output_ceiling = settings.ESTIMATE_MAX_OUTPUT_TOKENS
    suite = load_suite()
    sys.stderr.write(f"Use the current standard rates from {_PRICING_PAGE}\n")
    prices = {
        model: Prices(_read_price(model, "input"), _read_price(model, "output")) for model in MODELS
    }
    async with make_anthropic_client() as client:

        async def run_case(model: str, case: ComparisonCase) -> list[ProviderResult]:
            provider = AnthropicEstimateProvider(
                client, model, "low", input_ceiling, output_ceiling
            )
            result = await provider.estimate(case.trip)
            if isinstance(result, ProviderFailure) and result.kind == "invalid_output":
                return [result, await provider.estimate(case.trip)]
            return [result]

        candidates, stopped = await compare(suite, prices, input_ceiling, output_ceiling, run_case)
    sys.stdout.write(_report(candidates, prices, len(suite.cases), input_ceiling, stopped))


if __name__ == "__main__":
    asyncio.run(main())
