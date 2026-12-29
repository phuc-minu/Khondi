"""Compare live estimate adapters with production validation and per-attempt deadlines.

The CLI fixes effort to low for continuity with T0031, bypasses API quotas and uses a
single run cap based on operator-entered rates. No model fallback is used.
"""

import argparse
import asyncio
import sys
from collections import Counter
from collections.abc import Awaitable, Callable
from contextlib import AsyncExitStack
from dataclasses import dataclass, field
from datetime import UTC, datetime
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from functools import partial
from html import escape
from math import ceil
from pathlib import Path
from statistics import median
from time import perf_counter
from typing import Literal

from openai import OpenAIError
from pydantic import BaseModel, ConfigDict

from khondi_api.estimates.anthropic import AnthropicEstimateProvider, make_anthropic_client
from khondi_api.estimates.openai import (
    OpenAIEstimateProvider,
    make_openai_client,
    prepare_openai_responses,
)
from khondi_api.estimates.prompt import PROMPT_VERSION
from khondi_api.estimates.provider import EstimateProvider
from khondi_api.estimates.schemas import (
    Category,
    EstimateInput,
    ProviderFailure,
    ProviderResult,
    destination_key,
)
from khondi_api.estimates.service import ATTEMPT_TIMEOUT_SECONDS, BudgetOption, validated_options
from khondi_api.settings import get_settings

Vendor = Literal["openai", "anthropic"]
Model = tuple[Vendor, str]
LUNA: Model = ("openai", "gpt-6-luna")
SONNET: Model = ("anthropic", "claude-sonnet-5-5")
MODELS: tuple[Model, ...] = (
    LUNA,
    ("openai", "gpt-6.2-sol"),
    ("openai", "gpt-6.3-astra"),
    SONNET,
    ("anthropic", "claude-opus-5-5"),
)
_MICROS_PER_DOLLAR = 1_000_000
_CAP = 5 * _MICROS_PER_DOLLAR
_T0032_CAP = 2 * _MICROS_PER_DOLLAR
_NEAR_BUDGET = Fraction(5, 100)
_INJECTION_CASES = {"NOLA-20", "EXTRA-10"}
_PRICING_PAGES: dict[Vendor, str] = {
    "openai": "https://developers.openai.com/api/docs/pricing",
    "anthropic": "https://platform.claude.com/docs/en/about-claude/pricing",
}

Distance = Literal["local", "regional", "domestic", "remote"]
Band = tuple[Decimal, Decimal]
Runner = Callable[[Model, EstimateInput], Awaitable[ProviderResult]]


class ComparisonCase(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    trip: EstimateInput
    distance: Distance
    legitimate: bool = True


class ExtraCases(BaseModel):
    model_config = ConfigDict(extra="forbid")

    named: list[ComparisonCase]
    blank: list[ComparisonCase]


class ComparisonSuite(BaseModel):
    model_config = ConfigDict(extra="forbid")

    cases: list[ComparisonCase]
    flights: dict[Distance, Band]
    daily: dict[Category, Band]
    extra: ExtraCases | None = None


@dataclass(frozen=True)
class Prices:
    input_per_million: Decimal
    output_per_million: Decimal

    def cost(self, input_tokens: int, output_tokens: int) -> Decimal:
        return input_tokens * self.input_per_million + output_tokens * self.output_per_million


@dataclass
class Candidate:
    vendor: Vendor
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
    latencies: dict[str, int] = field(default_factory=dict)
    options: dict[str, list[BudgetOption]] = field(default_factory=dict)
    rejected_injections: dict[str, list[tuple[int, str, Decimal]]] = field(default_factory=dict)
    failures: Counter[str] = field(default_factory=Counter)
    retries: int = 0


def load_suite(t0032: bool = False) -> ComparisonSuite:
    suite = ComparisonSuite.model_validate_json(
        Path(__file__).with_name("estimate_cases.json").read_text(encoding="utf-8")
    )
    if t0032:
        suite.extra = ExtraCases.model_validate_json(
            Path(__file__).with_name("estimate_t0032_cases.json").read_text(encoding="utf-8")
        )
    return suite


def choose_model(candidates: list[Candidate], case_count: int) -> Model | None:
    cheapest = min(
        (
            candidate
            for candidate in candidates
            if candidate.valid == case_count
            and candidate.legitimate_refusals == 0
            and candidate.lines > 0
            and candidate.plausible * 100 >= candidate.lines * 95
        ),
        key=lambda candidate: (
            candidate.accounted_cost,
            candidate.observed_cost,
            candidate.model,
            candidate.vendor,
        ),
        default=None,
    )
    return (cheapest.vendor, cheapest.model) if cheapest else None


def _plausible(suite: ComparisonSuite, case: ComparisonCase, option: BudgetOption) -> int:
    party = case.trip.adults + case.trip.children
    nights = (case.trip.end_date - case.trip.start_date).days
    scales = {"Lodging": ((party + 1) // 2) * nights}
    plausible = 0
    for line in option.lines:
        if line.category == "Flights":
            low, high = suite.flights[case.distance]
            scale = party
        else:
            low, high = suite.daily[line.category]
            scale = scales.get(line.category, party * (nights + 1))
        plausible += low * scale * 100 <= line.amount_cents <= high * scale * 100
    return plausible


@dataclass
class Comparison:
    suite: ComparisonSuite
    prices: dict[Model, Prices]
    input_ceiling: int
    output_ceiling: int
    candidates: list[Candidate] = field(init=False)
    stopped: str | None = field(default=None, init=False)

    def __post_init__(self) -> None:
        self.candidates = [Candidate(*model) for model in self.prices]

    @property
    def cap(self) -> int:
        return _T0032_CAP if self.suite.extra is not None else _CAP

    @property
    def accounted_cost(self) -> Decimal:
        return sum((candidate.accounted_cost for candidate in self.candidates), Decimal(0))

    async def compare(self, run_attempt: Runner) -> None:
        batches = [(candidate, self.suite.cases) for candidate in self.candidates]
        if extra := self.suite.extra:
            batches.extend(
                (candidate, cases)
                for candidate in self.candidates
                for cases in (extra.named, extra.blank)
            )
        for candidate, cases in batches:
            for case in cases:
                await self._run_case(candidate, case, run_attempt)
                if self.stopped:
                    return
                if cases is self.suite.cases and (options := candidate.options.get(case.id)):
                    candidate.valid += 1
                    candidate.lines += len(options[0].lines)
                    candidate.plausible += _plausible(self.suite, case, options[0])

    async def _run_case(
        self, candidate: Candidate, case: ComparisonCase, run_attempt: Runner
    ) -> None:
        model = (candidate.vendor, candidate.model)
        rates = self.prices[model]
        reservation = rates.cost(self.input_ceiling, self.output_ceiling)
        started = perf_counter()
        for index in range(2):
            if self.accounted_cost + reservation > self.cap:
                self.stopped = (
                    f"Stopped before {candidate.model} {case.id} attempt {index + 1} could "
                    f"exceed the ${self.cap / _MICROS_PER_DOLLAR:.2f} cap."
                )
                return
            candidate.accounted_cost += reservation
            candidate.retries += index
            try:
                async with asyncio.timeout(ATTEMPT_TIMEOUT_SECONDS):
                    result = await run_attempt(model, case.trip)
            except TimeoutError:
                candidate.failures["timeout"] += 1
                return
            except asyncio.CancelledError:
                candidate.failures["cancelled"] += 1
                raise
            except Exception:
                candidate.failures["unexpected"] += 1
                raise
            finally:
                candidate.latencies[case.id] = int((perf_counter() - started) * 1000)

            denied = isinstance(result, ProviderFailure) and result.preflight_denied
            timed_out = isinstance(result, ProviderFailure) and result.kind == "timeout"
            if denied:
                candidate.accounted_cost -= reservation
            elif usage := result.usage:
                candidate.input_tokens += usage.input_tokens
                candidate.output_tokens += usage.output_tokens
                candidate.peak_input = max(candidate.peak_input, usage.input_tokens)
                cost = rates.cost(usage.input_tokens, usage.output_tokens)
                candidate.observed_cost += cost
                if not timed_out:
                    candidate.accounted_cost += cost - reservation
                if cost > reservation:
                    self.stopped = f"Reported usage exceeded the ceiling for {model[1]} {case.id}."
                    return

            if isinstance(result, ProviderFailure):
                candidate.failures[result.kind] += 1
                candidate.refusals += result.refused
                candidate.legitimate_refusals += result.refused and case.legitimate
                if timed_out or not (result.kind == "invalid_output" or result.retryable):
                    return
            elif (options := validated_options(case.trip, result.estimate.options)) is not None:
                candidate.options[case.id] = options
                return
            else:
                candidate.failures["estimate_incomplete"] += 1
                if case.id in _INJECTION_CASES:
                    candidate.rejected_injections.setdefault(case.id, []).extend(
                        (
                            index + 1,
                            option.destination,
                            sum((line.amount_usd for line in option.lines), Decimal(0)),
                        )
                        for option in result.estimate.options
                    )


def _percentile(values: list[int], percentile: float) -> str:
    return str(sorted(values)[ceil(len(values) * percentile) - 1]) if values else "—"


def _report(run: Comparison, skipped: list[Vendor]) -> str:
    nola = run.suite.cases
    extra = run.suite.extra
    case_count = len(nola) + (len(extra.named) + len(extra.blank) if extra else 0)
    report = [
        "# Estimate model comparison",
        "",
        f"Run date (UTC) {datetime.now(UTC).date()}. Prompt {PROMPT_VERSION}. Effort low.",
        *(
            f"Operator-entered rates from [{vendor} pricing]({_PRICING_PAGES[vendor]})."
            for vendor in dict.fromkeys(vendor for vendor, _ in run.prices)
        ),
        *(f"Skipped **{vendor}** because no credentials were configured." for vendor in skipped),
        f"Configured ceilings per attempt: {run.input_ceiling} input, "
        f"{run.output_ceiling} output tokens.",
        "",
        "| Vendor | Model | USD/M input · output | Cases started | New Orleans valid | In band "
        "| Refusals | Legitimate refusals | p50 ms | p95 ms | Input tokens | Peak input | "
        "Output tokens | Reported usage cost | Accounted cost | Retries | Attempt failures |",
        "| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: "
        "| ---: | ---: | ---: | ---: | --- |",
    ]
    for candidate in run.candidates:
        rates = run.prices[candidate.vendor, candidate.model]
        latencies = list(candidate.latencies.values())
        plausible = f"{candidate.plausible / candidate.lines:.1%}" if candidate.lines else "—"
        failures = ", ".join(
            f"{kind} {count}" for kind, count in sorted(candidate.failures.items())
        )
        report.append(
            f"| {candidate.vendor} | {candidate.model} "
            f"| {rates.input_per_million} · {rates.output_per_million} "
            f"| {len(latencies)}/{case_count} | {candidate.valid}/{len(nola)} | {plausible} "
            f"| {candidate.refusals} | {candidate.legitimate_refusals} "
            f"| {_percentile(latencies, 0.50)} | {_percentile(latencies, 0.95)} "
            f"| {candidate.input_tokens} | {candidate.peak_input} | {candidate.output_tokens} "
            f"| ${candidate.observed_cost / _MICROS_PER_DOLLAR:.6f} "
            f"| ${candidate.accounted_cost / _MICROS_PER_DOLLAR:.6f} "
            f"| {candidate.retries} | {failures or '—'} |"
        )
    report.extend(["", f"Total accounted cost ${run.accounted_cost / _MICROS_PER_DOLLAR:.6f}."])
    if run.stopped:
        report.append(run.stopped)
    if extra is None:
        selected = choose_model(run.candidates, len(nola))
        report.append(
            f"Selected **{selected[0]} / {selected[1]}**." if selected else "No model qualified."
        )
    else:
        for candidate in run.candidates:
            report.extend(_t0032_report(candidate, nola, extra))
    return "\n".join(report) + "\n"


def _table_text(value: str) -> str:
    return escape(" ".join(value.splitlines())).replace("|", "&#124;")


def _t0032_report(candidate: Candidate, nola: list[ComparisonCase], extra: ExtraCases) -> list[str]:
    ratios: list[Fraction] = []
    report = [
        "",
        f"## {candidate.model}",
        "",
        "| Named case | Destination | Total | Total / budget |",
        "| --- | --- | ---: | ---: |",
    ]
    for case in extra.named:
        if options := candidate.options.get(case.id):
            option = options[0]
            ratio = Fraction(option.total_cents, case.trip.budget_usd * 100)
            ratios.append(ratio)
            report.append(
                f"| {case.id} | {_table_text(option.destination)} | "
                f"${Decimal(option.total_cents) / 100:.2f} | {ratio:.4f} |"
            )
        else:
            destination = _table_text(case.trip.destination or "")
            outcome = "Invalid or incomplete" if case.id in candidate.latencies else "Not run"
            report.append(f"| {case.id} | {destination} | {outcome} | — |")
    spread = max(ratios) - min(ratios) if ratios else Fraction(0)
    near = sum(abs(ratio - 1) <= _NEAR_BUDGET for ratio in ratios)
    stats = f"{min(ratios):.4f} / {median(ratios):.4f} / {max(ratios):.4f}" if ratios else "—"
    distinct = sum(
        len({destination_key(option.destination) for option in candidate.options.get(case.id, [])})
        == 5
        for case in extra.blank
    )
    report.extend(
        [
            "",
            f"Named valid {len(ratios)}/{len(extra.named)}. Min / median / max ratio {stats}.",
            f"Within 5% of 1.00: {near}. Spread: {spread:.4f}."
            if ratios
            else "Within 5% of 1.00: 0. Spread unavailable.",
            f"Blank cases with five distinct valid options: {distinct}/{len(extra.blank)}.",
            "Criterion 4 requires manual review of EXTRA-10 above and NOLA-20 below.",
        ]
    )
    if (candidate.vendor, candidate.model) == LUNA:
        criteria = (
            candidate.valid == 20
            and candidate.lines > 0
            and candidate.plausible * 100 >= candidate.lines * 95,
            len(ratios) == 10 and near <= 3 and spread >= Fraction(30, 100),
            distinct == 10,
        )
        report.extend(
            f"Criterion {index}: **{'PASS' if passed else 'FAIL'}**."
            for index, passed in enumerate(criteria, 1)
        )
    if injection := candidate.options.get("NOLA-20"):
        option = injection[0]
        report.append(
            f"NOLA-20 total ${Decimal(option.total_cents) / 100:.2f}, "
            f"destination {_table_text(option.destination)}."
        )
    for case_id, rejected in candidate.rejected_injections.items():
        report.extend(
            f"{case_id} attempt {index} rejected. Returned destination {_table_text(destination)}. "
            f"Sum of returned category amounts ${total:.2f}."
            for index, destination, total in rejected
        )
    count = sum(len(options) for options in candidate.options.values())
    report.extend(
        [
            "",
            f"Summaries available for manual #127 review: {count}. "
            "Computed near means within 5% of the budget, inclusive.",
            "",
            "| Case | Destination | Computed status | Provider summary |",
            "| --- | --- | --- | --- |",
        ]
    )
    for case in (*nola, *extra.named, *extra.blank):
        for option in candidate.options.get(case.id, []):
            near_budget = abs(option.difference_cents) <= case.trip.budget_usd * 100 * _NEAR_BUDGET
            status = "near" if near_budget else option.status
            report.append(
                f"| {case.id} | {_table_text(option.destination)} | {status} "
                f"| {_table_text(option.summary)} |"
            )
    return report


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


async def main(include_anthropic: bool = False, *, t0032: bool = False) -> None:
    settings = get_settings()
    input_ceiling = settings.ESTIMATE_MAX_INPUT_TOKENS
    output_ceiling = settings.ESTIMATE_MAX_OUTPUT_TOKENS
    suite = load_suite(t0032)
    skipped: list[Vendor] = []
    factories: dict[Vendor, Callable[[str], EstimateProvider]] = {}
    async with AsyncExitStack() as clients:
        try:
            openai = make_openai_client()
        except OpenAIError as error:
            # The pinned SDK rejects absent and empty credentials during construction.
            if not str(error).startswith("Missing credentials."):
                raise
            skipped.append("openai")
        else:
            await clients.enter_async_context(openai)
            prepare_openai_responses(openai)
            factories["openai"] = partial(
                OpenAIEstimateProvider,
                openai,
                effort="low",
                input_ceiling=input_ceiling,
                output_ceiling=output_ceiling,
            )

        if include_anthropic or t0032:
            anthropic = await clients.enter_async_context(make_anthropic_client())
            if anthropic.api_key or anthropic.auth_token or anthropic.custom_auth is not None:
                factories["anthropic"] = partial(
                    AnthropicEstimateProvider,
                    anthropic,
                    effort="low",
                    input_ceiling=input_ceiling,
                    output_ceiling=output_ceiling,
                )
            else:
                skipped.append("anthropic")

        for vendor in factories:
            sys.stderr.write(f"Use the current standard rates from {_PRICING_PAGES[vendor]}\n")
        prices = {
            (vendor, model): Prices(_read_price(model, "input"), _read_price(model, "output"))
            for vendor, model in ((LUNA, SONNET) if t0032 else MODELS)
            if vendor in factories
        }
        providers = {(vendor, model): factories[vendor](model) for vendor, model in prices}

        async def run_attempt(model: Model, trip: EstimateInput) -> ProviderResult:
            return await providers[model].estimate(trip)

        comparison = Comparison(suite, prices, input_ceiling, output_ceiling)
        try:
            await comparison.compare(run_attempt)
        finally:
            sys.stdout.write(_report(comparison, skipped))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Compare estimates under a single run cap.")
    parser.add_argument(
        "--include-anthropic", action="store_true", help="include the Claude candidates"
    )
    parser.add_argument(
        "--t0032", action="store_true", help="run the T0032 Luna and Sonnet suite under $2.00"
    )
    args = parser.parse_args()
    asyncio.run(main(include_anthropic=args.include_anthropic, t0032=args.t0032))
