from datetime import UTC, date, datetime
from typing import Annotated
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse
from pydantic import ValidationError, field_validator
from sqlalchemy.exc import SQLAlchemyError

from khondi_api.auth import VerifiedAccount, verify_account
from khondi_api.db import make_engine
from khondi_api.estimates.attempt import Attempt, EstimateError, track_attempt
from khondi_api.estimates.fixture import FixtureEstimateProvider
from khondi_api.estimates.limits import count_request, in_flight
from khondi_api.estimates.provider import EstimateProvider
from khondi_api.estimates.schemas import EstimateInput
from khondi_api.estimates.service import BudgetEstimate, generate
from khondi_api.settings import Settings, get_settings

router = APIRouter()
CHICAGO = ZoneInfo("America/Chicago")


class EstimateRequest(EstimateInput):
    @field_validator("start_date")
    @classmethod
    def validate_start(cls, start: date) -> date:
        if not 0 <= (start - datetime.now(CHICAGO).date()).days <= 365:
            raise ValueError("start date must be within the next 365 days")
        return start


def get_provider(settings: Annotated[Settings, Depends(get_settings)]) -> EstimateProvider:
    return {"fixture": FixtureEstimateProvider}[settings.ESTIMATE_PROVIDER]()


async def estimate_error(_request: Request, error: Exception) -> JSONResponse:
    assert isinstance(error, EstimateError)
    return JSONResponse(status_code=error.status, content=error.body)


@router.post(
    "/v1/budget-estimates",
    response_model=BudgetEstimate,
    openapi_extra={
        "requestBody": {
            "required": True,
            "content": {"application/json": {"schema": EstimateRequest.model_json_schema()}},
        }
    },
)
async def estimate_budget(
    request: Request,
    account: Annotated[VerifiedAccount, Depends(verify_account)],
    attempt: Annotated[Attempt, Depends(track_attempt)],
    provider: Annotated[EstimateProvider, Depends(get_provider)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> BudgetEstimate:
    try:
        trip = EstimateRequest.model_validate_json(await request.body())
    except ValidationError as error:
        fields = []
        for issue in error.errors(include_input=False, include_context=False):
            loc = issue["loc"]
            field = loc[0] if loc and loc[0] in EstimateRequest.model_fields else "body"
            message = "Unknown field." if issue["type"] == "extra_forbidden" else issue["msg"]
            fields.append({"field": field, "message": message})
        raise EstimateError(
            422, "invalid_input", "Check the trip details.", fields=fields
        ) from None

    engine = make_engine(settings.database_dsn)
    day = datetime.now(UTC).date()
    try:
        async with in_flight(engine, account.subject):
            await count_request(engine, account.subject, day, settings.ESTIMATE_DAILY_LIMIT)
            return await generate(provider, trip, attempt)
    except (SQLAlchemyError, OSError, TimeoutError):
        raise EstimateError(
            503,
            "provider_unavailable",
            "Estimates are temporarily unavailable.",
            reason="unavailable",
        ) from None
    finally:
        await engine.dispose()
