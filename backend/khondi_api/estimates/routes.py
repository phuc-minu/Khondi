import asyncio
from datetime import UTC, date, datetime
from math import ceil, floor
from typing import Annotated
from zoneinfo import ZoneInfo

from anthropic import AsyncAnthropic
from anyio import CancelScope
from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse
from openai import AsyncOpenAI
from pydantic import BaseModel, ValidationError, field_validator
from sqlalchemy.exc import SQLAlchemyError

from khondi_api.auth import VerifiedAccount, verify_account
from khondi_api.db import make_engine
from khondi_api.estimates.anthropic import AnthropicEstimateProvider
from khondi_api.estimates.attempt import Attempt, EstimateError, track_attempt
from khondi_api.estimates.fixture import FixtureEstimateProvider
from khondi_api.estimates.limits import count_request, in_flight, reserve, settle
from khondi_api.estimates.openai import OpenAIEstimateProvider
from khondi_api.estimates.provider import EstimateProvider
from khondi_api.estimates.schemas import EstimateInput
from khondi_api.estimates.service import BudgetEstimate, generate, price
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


async def get_provider(
    request: Request, settings: Annotated[Settings, Depends(get_settings)]
) -> EstimateProvider:
    if settings.ESTIMATE_PROVIDER == "anthropic":
        client = request.app.state.estimate_client
        model = settings.ESTIMATE_MODEL
        assert isinstance(client, AsyncAnthropic) and model is not None
        return AnthropicEstimateProvider(
            client,
            model,
            settings.ESTIMATE_EFFORT,
            settings.ESTIMATE_MAX_INPUT_TOKENS,
            settings.ESTIMATE_MAX_OUTPUT_TOKENS,
        )
    if settings.ESTIMATE_PROVIDER == "openai":
        client = request.app.state.estimate_client
        model = settings.ESTIMATE_MODEL
        assert isinstance(client, AsyncOpenAI) and model is not None
        return OpenAIEstimateProvider(
            client,
            model,
            settings.ESTIMATE_EFFORT,
            settings.ESTIMATE_MAX_INPUT_TOKENS,
            settings.ESTIMATE_MAX_OUTPUT_TOKENS,
        )
    return FixtureEstimateProvider(
        settings.ESTIMATE_MAX_INPUT_TOKENS, settings.ESTIMATE_MAX_OUTPUT_TOKENS
    )


async def estimate_error(_request: Request, error: Exception) -> JSONResponse:
    assert isinstance(error, EstimateError)
    return JSONResponse(status_code=error.status, content=error.body)


def request_schema(model: type[BaseModel]) -> dict[str, object]:
    return {
        "requestBody": {
            "required": True,
            "content": {"application/json": {"schema": model.model_json_schema()}},
        }
    }


async def parse_request[T: BaseModel](request: Request, model: type[T]) -> T:
    try:
        return model.model_validate_json(await request.body())
    except ValidationError as error:
        fields = []
        for issue in error.errors(include_input=False, include_context=False):
            loc = issue["loc"]
            field = loc[0] if loc and loc[0] in model.model_fields else "body"
            message = "Unknown field." if issue["type"] == "extra_forbidden" else issue["msg"]
            fields.append({"field": field, "message": message})
        raise EstimateError(
            422, "invalid_input", "Check the trip details.", fields=fields
        ) from None


@router.post(
    "/v1/budget-estimates",
    response_model=BudgetEstimate,
    openapi_extra=request_schema(EstimateRequest),
)
async def estimate_budget(
    request: Request,
    account: Annotated[VerifiedAccount, Depends(verify_account)],
    attempt: Annotated[Attempt, Depends(track_attempt)],
    provider: Annotated[EstimateProvider, Depends(get_provider)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> BudgetEstimate:
    trip = await parse_request(request, EstimateRequest)
    engine = make_engine(settings.database_dsn)
    day = datetime.now(UTC).date()
    month = day.replace(day=1)
    maximum = ceil(
        2 * price(settings, settings.ESTIMATE_MAX_INPUT_TOKENS, settings.ESTIMATE_MAX_OUTPUT_TOKENS)
    )
    cap = floor(settings.ESTIMATE_MONTHLY_CAP_USD * 1_000_000)
    try:
        async with in_flight(engine, account.subject):
            await count_request(engine, account.subject, day, settings.ESTIMATE_DAILY_LIMIT)
            await reserve(engine, month, attempt.id, maximum, cap)
            try:
                return await generate(provider, trip, settings, attempt)
            finally:
                settlement = asyncio.create_task(
                    settle(engine, month, attempt.id, attempt.cost_microdollars)
                )
                try:
                    await asyncio.shield(settlement)
                except asyncio.CancelledError:
                    # Starlette's cancelled AnyIO scope can interrupt every subsequent
                    # await. Keep the engine alive until the transaction has committed.
                    with CancelScope(shield=True):
                        await settlement
                    raise
    except (SQLAlchemyError, OSError, TimeoutError):
        raise EstimateError(
            503,
            "provider_unavailable",
            "Estimates are temporarily unavailable.",
            reason="unavailable",
        ) from None
    finally:
        with CancelScope(shield=True):
            await engine.dispose()
