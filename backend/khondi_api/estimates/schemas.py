from datetime import date
from decimal import Decimal
from typing import Annotated, Literal, Self, get_args
from unicodedata import normalize

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    field_validator,
    model_validator,
)

PlaceText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=2, max_length=80)]


class EstimateInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    origin: PlaceText
    destination: PlaceText | None = None
    start_date: date
    end_date: date
    adults: int = Field(strict=True, ge=1, le=8)
    children: int = Field(strict=True, ge=0, le=6)
    budget_usd: int = Field(strict=True, ge=100, le=100_000)

    @field_validator("destination", mode="before")
    @classmethod
    def normalize_destination(cls, value: object) -> object:
        if isinstance(value, str) and value.strip().casefold() in {"", "anywhere"}:
            return None
        return value

    @model_validator(mode="after")
    def validate_nights(self) -> Self:
        if not 1 <= (self.end_date - self.start_date).days <= 14:
            raise ValueError("the trip must be 1 to 14 nights")
        return self


Category = Literal["Flights", "Lodging", "Food", "Local transport", "Activities", "Other"]
_CATEGORIES = frozenset(get_args(Category))
ShortText = Annotated[str, StringConstraints(min_length=1, max_length=200)]
Explanation = Annotated[str, StringConstraints(min_length=1, max_length=400)]
BreakdownLabel = Annotated[str, StringConstraints(min_length=1, max_length=80)]
UsdAmount = Annotated[Decimal, Field(ge=0, le=1_000_000, decimal_places=2)]


class ProviderBreakdownItem(BaseModel):
    model_config = ConfigDict(extra="forbid")

    label: BreakdownLabel
    amount_usd: UsdAmount


class ProviderLine(BaseModel):
    model_config = ConfigDict(extra="forbid")

    category: Category
    amount_usd: UsdAmount
    basis: ShortText
    explanation: Explanation
    breakdown: list[ProviderBreakdownItem] = Field(min_length=1, max_length=6)

    @model_validator(mode="after")
    def validate_breakdown(self) -> Self:
        if sum(item.amount_usd for item in self.breakdown) != self.amount_usd:
            raise ValueError("breakdown items must add up to the category amount")
        return self


class ProviderOption(BaseModel):
    model_config = ConfigDict(extra="forbid")

    destination: PlaceText
    summary: ShortText
    lines: list[ProviderLine] = Field(min_length=len(_CATEGORIES), max_length=len(_CATEGORIES))
    assumptions: list[ShortText] = Field(min_length=1, max_length=8)
    not_included: list[ShortText] = Field(max_length=8)

    @model_validator(mode="after")
    def validate_categories(self) -> Self:
        if {line.category for line in self.lines} != _CATEGORIES:
            raise ValueError("each estimate category must appear exactly once")
        return self


def destination_key(destination: str) -> str:
    return " ".join(normalize("NFKC", destination).casefold().split())


class ProviderEstimate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    options: list[ProviderOption] = Field(min_length=1, max_length=5)

    @model_validator(mode="after")
    def validate_options(self) -> Self:
        if len(self.options) not in (1, 5):
            raise ValueError("an estimate must contain one or five options")
        if len({destination_key(option.destination) for option in self.options}) != len(
            self.options
        ):
            raise ValueError("each destination must appear exactly once")
        return self


class ProviderUsage(BaseModel):
    model_config = ConfigDict(extra="forbid")

    model: str
    prompt_version: str
    input_tokens: int = Field(strict=True, ge=0)
    output_tokens: int = Field(strict=True, ge=0)
    latency_ms: int = Field(strict=True, ge=0)


class ProviderSuccess(BaseModel):
    model_config = ConfigDict(extra="forbid")

    estimate: ProviderEstimate
    usage: ProviderUsage
    unreported_attempts: int = Field(default=0, ge=0)


FailureKind = Literal["timeout", "rate_limited", "unavailable", "invalid_output"]


class ProviderFailure(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kind: FailureKind
    usage: ProviderUsage | None
    unreported_attempts: int = Field(default=0, ge=0)
    refused: bool = False
    retryable: bool = False
    preflight_denied: bool = False


ProviderResult = ProviderSuccess | ProviderFailure
