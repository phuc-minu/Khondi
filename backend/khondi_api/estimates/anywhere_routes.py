import asyncio
import logging
import unicodedata
from collections.abc import AsyncIterator, Awaitable, Callable, Coroutine
from contextlib import asynccontextmanager
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from math import ceil, floor
from time import perf_counter
from typing import Annotated
from uuid import uuid4

from anyio import CancelScope
from fastapi import APIRouter, Depends, Request, Response
from openai import AsyncOpenAI
from pydantic import BaseModel, SecretStr
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncEngine

from khondi_api.auth import VerifiedAccount, verify_session
from khondi_api.db import make_engine
from khondi_api.estimates.anywhere import (
    AnywhereList,
    AnywhereReport,
    DetailRefusal,
    DetailSelection,
    matches_origin,
)
from khondi_api.estimates.anywhere_provider import (
    COUNTRY_LIST,
    DETAIL,
    INPUT_CEILING,
    LIST,
    MODEL,
    InvalidDetail,
    Prompt,
    Result,
    fixture_detail,
    fixture_list,
)
from khondi_api.estimates.attempt import Attempt, EstimateError, record_attempt
from khondi_api.estimates.claims import DetailClaim, report_time
from khondi_api.estimates.limits import count_request, in_flight, reserve, settle
from khondi_api.estimates.report_token import ReportOption, ReportState, sign_report, verify_report
from khondi_api.estimates.routes import EstimateRequest, parse_request, request_schema
from khondi_api.estimates.schemas import (
    Category,
    EstimateInput,
    ProviderFailure,
    ProviderOption,
    destination_key,
)
from khondi_api.estimates.service import BreakdownItem, BudgetOption, budget_option
from khondi_api.settings import Settings, get_settings

router = APIRouter()
logger = logging.getLogger(__name__)
_REPORT_PATH = "/v1/anywhere-reports"


class IssuedAnywhereReport(AnywhereReport):
    report_token: str
    expires_at: datetime


def unavailable(reason: str = "unavailable") -> EstimateError:
    return EstimateError(
        503, "provider_unavailable", "Anywhere estimates are unavailable.", reason=reason
    )


def cost(input_tokens: int, output_tokens: int) -> int:
    return ceil(Decimal("0.10") * input_tokens + Decimal("0.50") * output_tokens)


def check_list(listing: AnywhereList, trip: EstimateInput, country: str | None) -> None:
    traveller_nights = (trip.adults + trip.children) * (trip.end_date - trip.start_date).days
    counts = {
        "lodging_below_minimum": sum(
            option.amounts.lodging < 1500 * traveller_nights for option in listing.options
        ),
        "food_below_minimum": sum(
            option.amounts.food < 1000 * traveller_nights for option in listing.options
        ),
        "origin_match": sum(
            matches_origin(trip.origin, option.destination) for option in listing.options
        ),
        "country_name": sum(
            destination_key(option.destination) == country for option in listing.options
        ),
    }
    for reason, count in counts.items():
        if count:
            logger.info("anywhere.list_refused", extra={"reason": reason, "count": count})
    if any(counts.values()):
        raise ValueError("list validation failed")


def check_round_trip_exclusion(
    detail: ProviderOption, trip: EstimateInput, option: ReportOption
) -> None:
    if not (option.amounts.flights or option.amounts.local_transport):
        return

    def sentence_key(text: str) -> str:
        text = " ".join(text.casefold().split())
        while text and unicodedata.category(text[-1]).startswith("P"):
            text = text[:-1].rstrip()
        return text

    exclusions = {
        sentence_key(f"Travel from {origin.strip()} to {destination.strip()} and return")
        for origin in (trip.origin, trip.origin.partition(",")[0])
        for destination in (option.destination, option.destination.partition(",")[0])
    }
    count = sum(sentence_key(entry) in exclusions for entry in detail.not_included)
    if count:
        raise DetailRefusal("round_trip_excluded", count)


def write_detail_basis(detail: BudgetOption, trip: EstimateInput) -> None:
    people = trip.adults + trip.children
    travellers = f"{people} {'traveller' if people == 1 else 'travellers'}"
    nights = (trip.end_date - trip.start_date).days
    stay = f"{nights} {'night' if nights == 1 else 'nights'}"
    has_airfare = any(line.category == "Flights" and line.amount_cents for line in detail.lines)
    basis: dict[Category, str] = {
        "Flights": f"Estimated round-trip airfare for {travellers}.",
        "Lodging": f"Estimated lodging for {travellers} for {stay}.",
        "Food": f"Estimated meals for {travellers} across the trip.",
        "Local transport": (
            "Estimated ground transport for the trip, such as transfers and local travel."
            if has_airfare
            else "Estimated ground transport for getting there and back by road or rail, "
            "and getting around during the trip."
        ),
        "Activities": "Estimated activities for the group.",
        "Other": "Estimated additional trip expenses.",
    }
    zero_basis: dict[Category, str] = {
        "Flights": "No airfare assumed.",
        "Local transport": "No ground transport costs assumed.",
        "Activities": "No paid activities assumed.",
        "Other": "No other expenses assumed.",
    }
    for line in detail.lines:
        text = basis[line.category]
        line.basis = zero_basis.get(line.category, text) if line.amount_cents == 0 else text
        if line.category == "Local transport":
            if not line.amount_cents:
                line.explanation = "Budget separately for any ground travel you may need."
                label = "Ground transport"
            elif has_airfare:
                line.explanation = "Round-trip airfare is listed separately under Flights."
                label = "Transfers and local travel"
            else:
                line.explanation = "This is one estimate for both parts of the trip."
                label = "Round trip and local travel"
            line.breakdown = [BreakdownItem(label=label, amount_cents=line.amount_cents)]


async def track_anywhere(
    request: Request, settings: Annotated[Settings, Depends(get_settings)]
) -> AsyncIterator[Attempt]:
    model = MODEL if settings.ESTIMATE_PROVIDER == "openai" else settings.ESTIMATE_PROVIDER
    prompt = LIST if request.url.path == _REPORT_PATH else DETAIL
    with record_attempt(
        Attempt(model=model, prompt_version=prompt.version), include_identifiers=False
    ) as attempt:
        yield attempt


async def complete_transaction(operation: Coroutine[None, None, None]) -> None:
    # A cancelled request still needs the transaction outcome before cleaning up the engine.
    task = asyncio.create_task(operation)
    interrupted = None
    with CancelScope(shield=True):
        while not task.done():
            try:
                await asyncio.shield(task)
            except asyncio.CancelledError as error:
                interrupted = error
        task.result()
    if interrupted is not None:
        raise interrupted


@dataclass(frozen=True)
class AnywhereSession:
    engine: AsyncEngine
    subject: str
    key: SecretStr
    client: AsyncOpenAI | None
    cap: int
    started: float
    attempt: Attempt

    async def generate[T: BaseModel, U](
        self,
        prompt: Prompt[T],
        content: str,
        day: date,
        fixture: Callable[[], Awaitable[Result[T]]],
        accept: Callable[[T], U],
        *,
        claim: DetailClaim | None = None,
    ) -> U:
        loop = asyncio.get_running_loop()
        deadline = self.started + prompt.seconds
        month = day.replace(day=1)
        maximum = cost(INPUT_CEILING, prompt.output_ceiling) if self.client is not None else 0
        incomplete = EstimateError(
            502, "estimate_incomplete", "An estimate could not be completed."
        )
        failure = incomplete
        for index in range(2):
            cutoff = deadline - (prompt.retry_minimum if index else 0)
            if loop.time() > cutoff:
                raise failure if index else unavailable("timeout")
            identifier = uuid4()
            charged = 0
            admitted = False
            provider_started = False

            async def admit() -> None:
                nonlocal admitted
                if claim is None:
                    await reserve(self.engine, month, identifier, maximum, self.cap)
                else:
                    await claim.reserve(month, identifier, maximum, self.cap)
                admitted = True

            try:
                await complete_transaction(admit())
                if loop.time() > cutoff:
                    raise failure if index else unavailable("timeout")
                charged = maximum
                provider_started = True
                self.attempt.attempts += 1
                started = perf_counter()
                try:
                    async with asyncio.timeout_at(deadline):
                        result = (
                            await fixture()
                            if self.client is None
                            else await prompt.complete(self.client, content, started)
                        )
                except TimeoutError:
                    raise unavailable("timeout") from None
                finally:
                    logger.info(
                        "anywhere.provider",
                        extra={
                            "prompt_version": prompt.version,
                            "provider_ms": round((perf_counter() - started) * 1000, 1),
                        },
                    )
                usage = result.usage if isinstance(result, ProviderFailure) else result[1]
                if usage is not None:
                    self.attempt.input_tokens += usage.input_tokens
                    self.attempt.output_tokens += usage.output_tokens
                    if self.client is not None:
                        charged = cost(usage.input_tokens, usage.output_tokens)
            finally:
                if admitted:

                    async def settle_charge() -> None:
                        await settle(self.engine, month, identifier, charged)
                        self.attempt.cost_microdollars += charged

                    try:
                        await complete_transaction(settle_charge())
                    finally:
                        if claim is not None and not provider_started:
                            await complete_transaction(claim.release(unstarted=True))
            if isinstance(result, ProviderFailure):
                if result.kind == "invalid_output":
                    if prompt is DETAIL:
                        reason = (
                            result.reason if isinstance(result, InvalidDetail) else "invalid_output"
                        )
                        logger.info("anywhere.detail_refused", extra={"reason": reason, "count": 1})
                    continue
                failure = unavailable(result.kind)
                if result.retryable and index == 0:
                    continue
                raise failure
            try:
                return accept(result[0])
            except ValueError as error:
                if prompt is DETAIL:
                    refusal = error if isinstance(error, DetailRefusal) else None
                    logger.info(
                        "anywhere.detail_refused",
                        extra={
                            "reason": refusal.reason if refusal else "invalid_output",
                            "count": refusal.count if refusal else 1,
                        },
                    )
                continue
        raise incomplete


@asynccontextmanager
async def session(
    request: Request,
    settings: Settings,
    account: VerifiedAccount,
    started: float,
    attempt: Attempt,
) -> AsyncIterator[AnywhereSession]:
    key = settings.REPORT_SIGNING_KEY
    if key is None or settings.ESTIMATE_PROVIDER == "anthropic":
        raise unavailable()
    client = None
    if settings.ESTIMATE_PROVIDER == "openai":
        client = request.app.state.estimate_client
        assert isinstance(client, AsyncOpenAI)
    engine = make_engine(settings.database_dsn)
    try:
        yield AnywhereSession(
            engine,
            account.subject,
            key,
            client,
            floor(settings.ESTIMATE_MONTHLY_CAP_USD * 1_000_000),
            started,
            attempt,
        )
    except (SQLAlchemyError, OSError):
        raise unavailable() from None
    finally:
        await complete_transaction(engine.dispose())


@router.post(
    _REPORT_PATH,
    response_model=IssuedAnywhereReport,
    openapi_extra=request_schema(EstimateRequest),
)
async def create_report(
    request: Request,
    response: Response,
    attempt: Annotated[Attempt, Depends(track_anywhere)],
    account: Annotated[VerifiedAccount, Depends(verify_session)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> IssuedAnywhereReport:
    started = asyncio.get_running_loop().time()
    async with session(request, settings, account, started, attempt) as work:
        trip = await parse_request(request, EstimateRequest)
        country = destination_key(trip.destination) if trip.destination is not None else None
        prompt = LIST if country is None else COUNTRY_LIST
        attempt.prompt_version = prompt.version
        content = prompt.input(trip)
        day = (await report_time(work.engine)).date()
        report_id = uuid4()

        def accept(listing: AnywhereList) -> tuple[AnywhereReport, AnywhereList]:
            check_list(listing, trip, country)
            return listing.report(report_id, trip.budget_usd * 100), listing

        async with in_flight(work.engine, account.subject):
            await count_request(work.engine, account.subject, day, settings.ESTIMATE_DAILY_LIMIT)
            report, listing = await work.generate(
                prompt, content, day, lambda: fixture_list(trip), accept
            )
            now = await report_time(work.engine)
            state = ReportState.from_list(report, listing, trip, now)
            response.headers["Cache-Control"] = "no-store"
            return IssuedAnywhereReport(
                **report.model_dump(),
                expires_at=state.expires_at,
                report_token=sign_report(state, account.subject, work.key),
            )


@router.post(
    "/v1/anywhere-details",
    response_model=BudgetOption,
    openapi_extra=request_schema(DetailSelection),
)
async def create_detail(
    request: Request,
    response: Response,
    attempt: Annotated[Attempt, Depends(track_anywhere)],
    account: Annotated[VerifiedAccount, Depends(verify_session)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> BudgetOption:
    started = asyncio.get_running_loop().time()
    async with session(request, settings, account, started, attempt) as work:
        selection = await parse_request(request, DetailSelection)
        now = await report_time(work.engine)
        state = verify_report(selection.report_token, account.subject, work.key, now)
        option = state.options[selection.option_index]
        content = DETAIL.input(state.trip, option)
        claim = DetailClaim(
            work.engine, account.subject, state.report_id, option.option_index, state.expires_at
        )

        def accept(detail: ProviderOption) -> BudgetOption:
            option.check_detail(detail)
            check_round_trip_exclusion(detail, state.trip, option)
            estimate = budget_option(detail, state.trip.budget_usd * 100, now)
            write_detail_basis(estimate, state.trip)
            return estimate

        try:
            detail = await work.generate(
                DETAIL,
                content,
                now.date(),
                lambda: fixture_detail(state.trip, option),
                accept,
                claim=claim,
            )
        finally:
            await complete_transaction(claim.release())
        response.headers["Cache-Control"] = "no-store"
        return detail
