from datetime import UTC, date, datetime, timedelta
from secrets import token_urlsafe
from uuid import uuid4

import pytest
from pydantic import SecretStr, ValidationError
from test_anywhere import sample

from khondi_api.estimates.anywhere import AnywhereList
from khondi_api.estimates.attempt import EstimateError
from khondi_api.estimates.report_token import ReportState, sign_report, verify_report
from khondi_api.estimates.schemas import EstimateInput
from khondi_api.settings import Settings


def test_owner_bound_report_token() -> None:
    key = SecretStr(token_urlsafe(32))
    subject = "synthetic-subject-µ"
    now = datetime.now(UTC)
    trip = EstimateInput(
        origin="Test City",
        start_date=date(2027, 1, 1),
        end_date=date(2027, 1, 3),
        adults=2,
        children=0,
        budget_usd=3200,
    )
    listing = AnywhereList.from_estimate(sample().estimate)
    report = listing.report(uuid4(), trip.budget_usd * 100)
    state = ReportState.from_list(report, listing, trip, now)
    token = sign_report(state, subject, key)
    assert state.expires_at == now + timedelta(minutes=30)
    assert verify_report(token, subject, key, state.expires_at - timedelta(microseconds=1)) == state
    assert [item.destination for item in state.options] == [
        item.destination for item in listing.options
    ]
    assert [item.option_index for item in state.options] == list(range(5))
    payload, signature = token.split(".")
    for invalid, owner, timestamp in (
        ("A" * 16385, subject, now),
        (f"{payload}.{signature}=", subject, now),
        (f"{payload}.{signature[1:]}", subject, now),
        (f"{payload[1:]}.{signature}", subject, now),
        (token, "other-owner", now),
        (token, subject, state.expires_at),
        (sign_report(state.model_copy(update={"version": "future"}), subject, key), subject, now),
    ):
        with pytest.raises(EstimateError) as error:
            verify_report(invalid, owner, key, timestamp)
        assert (error.value.status, error.value.body["code"]) == (410, "report_invalid")


def test_report_key_validation() -> None:
    settings = dict(ENVIRONMENT="ci", DATABASE_URL="postgresql://test@localhost/test")
    assert (
        Settings.model_validate({**settings, "REPORT_SIGNING_KEY": ""}).REPORT_SIGNING_KEY is None
    )
    throwaway = token_urlsafe(32)
    assert Settings.model_validate({**settings, "REPORT_SIGNING_KEY": throwaway}).REPORT_SIGNING_KEY
    for value, account in ((throwaway[:31], None), (throwaway, throwaway)):
        with pytest.raises(ValidationError, match="REPORT_SIGNING_KEY") as error:
            Settings.model_validate(
                {**settings, "REPORT_SIGNING_KEY": value, "ACCOUNT_LOG_HASH_KEY": account}
            )
        assert value not in str(error.value)
