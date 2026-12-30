from asyncio import timeout
from datetime import UTC, datetime
from decimal import Decimal
from math import ceil
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field

from khondi_api.estimates.anywhere import budget_order
from khondi_api.estimates.attempt import Attempt, EstimateError
from khondi_api.estimates.provider import EstimateProvider
from khondi_api.estimates.schemas import (
    BreakdownLabel,
    Category,
    EstimateInput,
    Explanation,
    PlaceText,
    ProviderFailure,
    ProviderOption,
    ShortText,
    destination_key,
)
from khondi_api.settings import Settings

ATTEMPT_TIMEOUT_SECONDS = 20


class BreakdownItem(BaseModel):
    label: BreakdownLabel
    amount_cents: int = Field(ge=0)


class EstimateLine(BaseModel):
    category: Category
    amount_cents: int
    basis: ShortText
    explanation: Explanation
    breakdown: list[BreakdownItem] = Field(min_length=1, max_length=6)


class BudgetOption(BaseModel):
    destination: PlaceText
    summary: ShortText
    lines: list[EstimateLine]
    total_cents: int
    difference_cents: int
    status: Literal["under", "on", "over"]
    assumptions: list[ShortText]
    not_included: list[ShortText]
    generated_at: datetime
    label: str = "AI estimate. Not a quote, a booking or a live price."


class BudgetEstimate(BaseModel):
    estimate_id: UUID
    currency: Literal["USD"] = "USD"
    budget_cents: int
    options: list[BudgetOption]


def _format_usd_cents(cents: int) -> str:
    dollars, remainder = divmod(cents, 100)
    return f"${dollars:,}.{remainder:02d}" if remainder else f"${dollars:,}"


def budget_option(option: ProviderOption, budget: int, generated_at: datetime) -> BudgetOption:
    lines = [
        EstimateLine(
            category=line.category,
            basis=line.basis,
            amount_cents=int(line.amount_usd * 100),
            explanation=line.explanation,
            breakdown=[
                BreakdownItem(label=item.label, amount_cents=int(item.amount_usd * 100))
                for item in line.breakdown
            ],
        )
        for line in option.lines
    ]
    total = sum(line.amount_cents for line in lines)
    difference = budget - total
    status: Literal["under", "on", "over"] = (
        "under" if difference > 0 else "over" if difference < 0 else "on"
    )
    budget_text = _format_usd_cents(budget)
    change = abs(difference)
    change_text = _format_usd_cents(change)
    if status == "on":
        summary = f"The estimated total matches your {budget_text} budget."
    elif change * 20 <= budget:
        summary = (
            f"The estimated total is close to your {budget_text} budget, at {change_text} {status}."
        )
    else:
        summary = f"The estimated total is {change_text} {status} your {budget_text} budget."
    return BudgetOption(
        destination=option.destination,
        summary=summary,
        lines=lines,
        total_cents=total,
        difference_cents=difference,
        status=status,
        assumptions=option.assumptions,
        not_included=option.not_included,
        generated_at=generated_at,
    )


def price(settings: Settings, input_tokens: int, output_tokens: int) -> Decimal:
    # Dollars per million tokens times tokens yields microdollars.
    return (
        input_tokens * settings.ESTIMATE_PRICE_INPUT_PER_MTOK_USD
        + output_tokens * settings.ESTIMATE_PRICE_OUTPUT_PER_MTOK_USD
    )


def validated_options(
    trip: EstimateInput, options: list[ProviderOption]
) -> list[BudgetOption] | None:
    if len(options) != (5 if trip.destination is None else 1):
        return None
    if trip.destination is not None and destination_key(options[0].destination) != destination_key(
        trip.destination
    ):
        return None
    budget = trip.budget_usd * 100
    generated_at = datetime.now(UTC)
    summaries = [budget_option(option, budget, generated_at) for option in options]
    if any(
        sum(item.amount_cents for item in line.breakdown) != line.amount_cents
        for option in summaries
        for line in option.lines
    ):
        return None
    summaries.sort(key=lambda option: budget_order(option.difference_cents, option.total_cents))
    return summaries


async def generate(
    provider: EstimateProvider, trip: EstimateInput, settings: Settings, attempt: Attempt
) -> BudgetEstimate:
    budget = trip.budget_usd * 100
    attempt_ceiling = price(
        settings, settings.ESTIMATE_MAX_INPUT_TOKENS, settings.ESTIMATE_MAX_OUTPUT_TOKENS
    )
    unknown_cost = Decimal(0)
    paid = settings.ESTIMATE_PROVIDER != "fixture"
    if paid and settings.ESTIMATE_MODEL is not None:
        attempt.model = settings.ESTIMATE_MODEL
    for index in range(2):
        if paid:
            # If cancellation or an unexpected response prevents accounting, settle the reservation.
            attempt.cost_microdollars = ceil(
                unknown_cost
                + price(settings, attempt.input_tokens, attempt.output_tokens)
                + attempt_ceiling
            )
        try:
            async with timeout(ATTEMPT_TIMEOUT_SECONDS):
                result = await provider.estimate(trip)
        except TimeoutError:
            raise EstimateError(
                503,
                "provider_unavailable",
                "The estimate provider is unavailable.",
                reason="timeout",
            ) from None
        if usage := result.usage:
            attempt.model, attempt.prompt_version = usage.model, usage.prompt_version
            attempt.input_tokens += usage.input_tokens
            attempt.output_tokens += usage.output_tokens
        if paid and usage is None and isinstance(result, ProviderFailure):
            if not result.preflight_denied:
                unknown_cost += attempt_ceiling
        attempt.cost_microdollars = ceil(
            price(settings, attempt.input_tokens, attempt.output_tokens) + unknown_cost
        )
        if isinstance(result, ProviderFailure):
            if result.kind == "invalid_output" or (result.retryable and index == 0):
                continue
            raise EstimateError(
                503,
                "provider_unavailable",
                "The estimate provider is unavailable.",
                reason=result.kind,
            )
        summaries = validated_options(trip, result.estimate.options)
        if summaries is None:
            continue
        return BudgetEstimate(
            estimate_id=attempt.id,
            budget_cents=budget,
            options=summaries,
        )
    raise EstimateError(502, "estimate_incomplete", "An estimate could not be completed.")
