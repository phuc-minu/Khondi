"""Compact Anywhere prices and the checks binding later details to them."""

from typing import Annotated, Literal, Self
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

from khondi_api.estimates.schemas import (
    PlaceText,
    ProviderEstimate,
    ProviderOption,
    destination_key,
)

Cents = Annotated[int, Field(strict=True, ge=0, le=100_000_000)]
Reason = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]


def budget_order(difference_cents: int, total_cents: int) -> tuple[bool, int]:
    return difference_cents < 0, total_cents


def matches_origin(origin: str, destination: str) -> bool:
    origin_parts = [part.strip() for part in destination_key(origin).split(",")]
    destination_parts = [part.strip() for part in destination_key(destination).split(",")]
    if len(origin_parts) == 1 or len(destination_parts) == 1:
        return origin_parts[0] == destination_parts[0]
    return origin_parts == destination_parts


class CategoryAmounts(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, serialize_by_alias=True)

    flights: Cents = Field(alias="Flights")
    lodging: Cents = Field(alias="Lodging")
    food: Cents = Field(alias="Food")
    local_transport: Cents = Field(alias="Local transport")
    activities: Cents = Field(alias="Activities")
    other: Cents = Field(alias="Other")

    @classmethod
    def from_detail(cls, detail: ProviderOption) -> Self:
        return cls.model_validate(
            {line.category: int(line.amount_usd * 100) for line in detail.lines}
        )

    def total(self) -> int:
        return (
            self.flights
            + self.lodging
            + self.food
            + self.local_transport
            + self.activities
            + self.other
        )


class DetailRefusal(ValueError):
    def __init__(
        self,
        reason: Literal["destination_changed", "amounts_changed", "round_trip_excluded"],
        count: int = 1,
    ) -> None:
        super().__init__(reason)
        self.reason = reason
        self.count = count


class AnywherePrice(BaseModel):
    model_config = ConfigDict(extra="forbid")

    destination: PlaceText
    amounts: CategoryAmounts

    def check_detail(self, detail: ProviderOption) -> None:
        # ProviderOption already validates the category set and item sums.
        if destination_key(detail.destination) != destination_key(self.destination):
            raise DetailRefusal("destination_changed")
        if CategoryAmounts.from_detail(detail) != self.amounts:
            raise DetailRefusal("amounts_changed")


class AnywhereOption(AnywherePrice):
    reason: Reason


class DetailSelection(BaseModel):
    model_config = ConfigDict(extra="forbid")

    report_token: str = Field(strict=True)
    option_index: int = Field(strict=True, ge=0, lt=5)


class AnywhereCard(BaseModel):
    option_index: int = Field(strict=True, ge=0, lt=5)
    destination: PlaceText
    reason: Reason
    total_cents: int
    difference_cents: int
    status: Literal["under", "on", "over"]
    label: str = "AI estimate. Not a quote, a booking or a live price."


class AnywhereReport(BaseModel):
    version: Literal["anywhere-v1"] = "anywhere-v1"
    report_id: UUID
    currency: Literal["USD"] = "USD"
    budget_cents: int
    options: list[AnywhereCard] = Field(min_length=5, max_length=5)


class AnywhereList(BaseModel):
    model_config = ConfigDict(extra="forbid")

    currency: Literal["USD"]
    options: list[AnywhereOption] = Field(min_length=5, max_length=5)

    @model_validator(mode="after")
    def distinct_destinations(self) -> Self:
        if len({destination_key(option.destination) for option in self.options}) != 5:
            raise ValueError("five distinct destinations required")
        return self

    @classmethod
    def from_estimate(cls, estimate: ProviderEstimate) -> Self:
        """Adapt the existing five-option fixture for contract replay."""
        return cls(
            currency="USD",
            options=[
                AnywhereOption(
                    destination=item.destination,
                    amounts=CategoryAmounts.from_detail(item),
                    reason=item.summary,
                )
                for item in estimate.options
            ],
        )

    def report(self, report_id: UUID, budget_cents: int) -> AnywhereReport:
        cards = []
        for index, option in enumerate(self.options):
            total = option.amounts.total()
            difference = budget_cents - total
            cards.append(
                AnywhereCard(
                    option_index=index,
                    destination=option.destination,
                    reason=option.reason,
                    total_cents=total,
                    difference_cents=difference,
                    status="under" if difference > 0 else "over" if difference < 0 else "on",
                )
            )
        cards.sort(key=lambda card: budget_order(card.difference_cents, card.total_cents))
        return AnywhereReport(report_id=report_id, budget_cents=budget_cents, options=cards)
