from asyncio import timeout
from datetime import UTC, datetime
from decimal import Decimal
from math import ceil
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field

from khondi_api.estimates.attempt import Attempt, EstimateError
from khondi_api.estimates.provider import EstimateProvider
from khondi_api.estimates.schemas import (
    BreakdownLabel,
    Category,
    EstimateInput,
    Explanation,
    ProviderFailure,
    ShortText,
)
from khondi_api.settings import Settings


class BreakdownItem(BaseModel):
    label: BreakdownLabel
    amount_cents: int = Field(ge=0)


class EstimateLine(BaseModel):
    category: Category
    amount_cents: int
    basis: ShortText
    explanation: Explanation
    breakdown: list[BreakdownItem] = Field(min_length=1, max_length=6)


class BudgetEstimate(BaseModel):
    estimate_id: UUID
    currency: Literal["USD"] = "USD"
    budget_cents: int
    lines: list[EstimateLine]
    total_cents: int
    difference_cents: int
    status: Literal["under", "on", "over"]
    assumptions: list[ShortText]
    not_included: list[ShortText]
    generated_at: datetime
    label: str = "AI estimate. Not a quote, a booking or a live price."


def price(settings: Settings, input_tokens: int, output_tokens: int) -> Decimal:
    # Dollars per million tokens times tokens yields microdollars.
    return (
        input_tokens * settings.ESTIMATE_PRICE_INPUT_PER_MTOK_USD
        + output_tokens * settings.ESTIMATE_PRICE_OUTPUT_PER_MTOK_USD
    )


async def generate(
    provider: EstimateProvider, trip: EstimateInput, settings: Settings, attempt: Attempt
) -> BudgetEstimate:
    budget = trip.budget_usd * 100
    attempt_ceiling = price(
        settings, settings.ESTIMATE_MAX_INPUT_TOKENS, settings.ESTIMATE_MAX_OUTPUT_TOKENS
    )
    unknown_cost = Decimal(0)
    if settings.ESTIMATE_PROVIDER == "anthropic" and settings.ESTIMATE_MODEL is not None:
        attempt.model = settings.ESTIMATE_MODEL
    for _ in range(2):
        if settings.ESTIMATE_PROVIDER == "anthropic":
            # If cancellation or an unexpected response prevents accounting, settle the reservation.
            attempt.cost_microdollars = ceil(2 * attempt_ceiling)
        try:
            async with timeout(20):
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
        unknown_cost += result.unreported_attempts * attempt_ceiling
        attempt.cost_microdollars = ceil(
            price(settings, attempt.input_tokens, attempt.output_tokens) + unknown_cost
        )
        if isinstance(result, ProviderFailure):
            if result.kind == "invalid_output":
                continue
            raise EstimateError(
                503,
                "provider_unavailable",
                "The estimate provider is unavailable.",
                reason=result.kind,
            )
        estimate = result.estimate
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
            for line in estimate.lines
        ]
        if any(
            line.amount_cents > 10 * budget
            or sum(item.amount_cents for item in line.breakdown) != line.amount_cents
            for line in lines
        ):
            continue
        total = sum(line.amount_cents for line in lines)
        difference = budget - total
        return BudgetEstimate(
            estimate_id=attempt.id,
            budget_cents=budget,
            lines=lines,
            total_cents=total,
            difference_cents=difference,
            status="under" if difference > 0 else "over" if difference < 0 else "on",
            assumptions=estimate.assumptions,
            not_included=estimate.not_included,
            generated_at=datetime.now(UTC),
        )
    raise EstimateError(502, "estimate_incomplete", "An estimate could not be completed.")
