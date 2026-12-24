from base64 import urlsafe_b64encode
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


@pytest.fixture
def report_state() -> ReportState:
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
    return ReportState.from_list(report, listing, trip, datetime.now(UTC))


def test_owner_bound_report_token(report_state: ReportState) -> None:
    key = SecretStr(token_urlsafe(32))
    subject = "synthetic-subject-µ"
    state = report_state
    now = state.issued_at
    listing = AnywhereList.from_estimate(sample().estimate)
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


def test_report_mac_binds_well_formed_trip_and_prices(report_state: ReportState) -> None:
    key = SecretStr(token_urlsafe(32))
    subject = "synthetic-subject"
    _, original_mac = sign_report(report_state, subject, key).split(".")
    changed = report_state.model_copy(deep=True)
    changed.trip.budget_usd += 100
    option = changed.options[0]
    option.amounts = option.amounts.model_copy(update={"food": option.amounts.food + 1})
    payload = changed.model_dump_json().encode()
    assert ReportState.model_validate_json(payload) == changed
    encoded = urlsafe_b64encode(payload).decode("ascii").rstrip("=")

    with pytest.raises(EstimateError) as error:
        verify_report(f"{encoded}.{original_mac}", subject, key, report_state.issued_at)
    assert (error.value.status, error.value.body["code"]) == (410, "report_invalid")


def test_report_rejects_correctly_signed_version_two(report_state: ReportState) -> None:
    key = SecretStr(token_urlsafe(32))
    subject = "synthetic-subject"
    version_two = report_state.model_copy(update={"version": 2})
    token = sign_report(version_two, subject, key)

    with pytest.raises(EstimateError) as error:
        verify_report(token, subject, key, report_state.issued_at)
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
