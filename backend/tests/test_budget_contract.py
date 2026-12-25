import asyncio
import json
from pathlib import Path
from typing import Annotated, Literal

import pytest
from httpx import Response
from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, TypeAdapter

from khondi_api.estimates.attempt import Attempt
from khondi_api.estimates.fixture import FixtureEstimateProvider
from khondi_api.estimates.schemas import EstimateInput
from khondi_api.estimates.service import BudgetEstimate, generate
from khondi_api.settings import Settings

FIXTURES = Path(__file__).resolve().parents[2] / "frontend" / "e2e" / "fixtures"


class ErrorBody(BaseModel):
    model_config = ConfigDict(extra="forbid")

    message: str


class SessionRequired(ErrorBody):
    code: Literal["unauthenticated"]


class AuthNotConfigured(ErrorBody):
    code: Literal["auth_not_configured"]


class FieldError(BaseModel):
    model_config = ConfigDict(extra="forbid")

    field: Literal[
        "body",
        "origin",
        "destination",
        "start_date",
        "end_date",
        "adults",
        "children",
        "budget_usd",
    ]
    message: str


class InvalidInput(ErrorBody):
    code: Literal["invalid_input"]
    fields: list[FieldError]


class DailyLimit(ErrorBody):
    code: Literal["limit_reached"]
    reason: Literal["daily"]
    resets_at: AwareDatetime


class InFlight(ErrorBody):
    code: Literal["limit_reached"]
    reason: Literal["in_flight"]


class Unavailable(ErrorBody):
    code: Literal["provider_unavailable"]
    reason: Literal["timeout", "rate_limited", "unavailable", "paused"]


class Incomplete(ErrorBody):
    code: Literal["estimate_incomplete"]


class ErrorFixture(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: int
    body: Annotated[
        SessionRequired
        | AuthNotConfigured
        | InvalidInput
        | Annotated[DailyLimit | InFlight, Field(discriminator="reason")]
        | Unavailable
        | Incomplete,
        Field(discriminator="code"),
    ]


def error_key(error: ErrorFixture) -> tuple[int, str, str | None]:
    body = error.body
    reason = body.reason if isinstance(body, (DailyLimit, InFlight, Unavailable)) else None
    return (error.status, body.code, reason)


def assert_budget_error_contract(response: Response) -> None:
    """Validate a real API error against the same contract as its shared fixture."""
    actual = ErrorFixture.model_validate({"status": response.status_code, "body": response.json()})
    assert error_key(actual) in fixture_keys()


def fixture_keys() -> set[tuple[int, str, str | None]]:
    errors: list[ErrorFixture] = TypeAdapter(list[ErrorFixture]).validate_json(
        (FIXTURES / "budget-errors.json").read_bytes()
    )
    return {error_key(error) for error in errors}


def test_budget_error_fixtures_match_the_api_contract() -> None:
    assert fixture_keys() == {
        (401, "unauthenticated", None),
        (422, "invalid_input", None),
        (429, "limit_reached", "daily"),
        (429, "limit_reached", "in_flight"),
        (502, "estimate_incomplete", None),
        (503, "auth_not_configured", None),
        (503, "provider_unavailable", "paused"),
        (503, "provider_unavailable", "rate_limited"),
        (503, "provider_unavailable", "timeout"),
        (503, "provider_unavailable", "unavailable"),
    }


@pytest.mark.parametrize(
    ("filename", "destination"),
    [
        ("budget-estimate.json", "New Orleans"),
        ("budget-options.json", None),
    ],
)
def test_success_fixture_matches_the_fixture_provider(
    filename: str, destination: str | None
) -> None:
    settings = Settings.model_validate(
        {
            "ENVIRONMENT": "ci",
            "DATABASE_URL": "postgresql://localhost/test",
            "REDIS_URL": "redis://localhost",
        }
    )
    raw = (FIXTURES / filename).read_bytes()
    recorded = BudgetEstimate.model_validate_json(raw)
    trip = EstimateInput.model_validate(
        {
            "origin": "SFO",
            "destination": destination,
            "start_date": "2026-12-03",
            "end_date": "2026-12-06",
            "adults": 2,
            "children": 0,
            "budget_usd": 3000,
        }
    )
    live = asyncio.run(generate(FixtureEstimateProvider(), trip, settings, Attempt()))
    live.estimate_id = recorded.estimate_id
    expected = json.loads(raw)
    order = [0] if destination else [3, 2, 0, 1, 4]
    expected["options"] = [expected["options"][index] for index in order]
    for actual, index in zip(live.options, order, strict=True):
        actual.generated_at = recorded.options[index].generated_at
    assert live.model_dump(mode="json") == expected
