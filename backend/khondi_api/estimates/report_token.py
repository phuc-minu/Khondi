import re
from base64 import urlsafe_b64decode, urlsafe_b64encode
from binascii import Error
from datetime import datetime, timedelta
from hmac import compare_digest, digest
from typing import Literal, Self
from uuid import UUID

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, SecretStr, ValidationError

from khondi_api.estimates.anywhere import AnywhereList, AnywherePrice, AnywhereReport
from khondi_api.estimates.attempt import EstimateError
from khondi_api.estimates.schemas import EstimateInput

_CONTEXT = b"khondi:anywhere-report:v1\x00"
_LIFETIME = timedelta(minutes=30)
_MAX_TOKEN_SIZE = 16 * 1024
_TOKEN_PART = re.compile(r"[A-Za-z0-9_-]+")


class ReportOption(AnywherePrice):
    option_index: int = Field(strict=True, ge=0, lt=5)


class ReportState(BaseModel):
    model_config = ConfigDict(extra="forbid")

    version: Literal[1]
    report_id: UUID
    issued_at: AwareDatetime
    expires_at: AwareDatetime
    trip: EstimateInput
    options: list[ReportOption] = Field(min_length=5, max_length=5)

    @classmethod
    def from_list(
        cls, report: AnywhereReport, listing: AnywhereList, trip: EstimateInput, now: datetime
    ) -> Self:
        return cls(
            version=1,
            report_id=report.report_id,
            issued_at=now,
            expires_at=now + _LIFETIME,
            trip=trip,
            options=[
                ReportOption(
                    option_index=index, destination=option.destination, amounts=option.amounts
                )
                for index, option in enumerate(listing.options)
            ],
        )


def invalid_report() -> EstimateError:
    return EstimateError(410, "report_invalid", "Start a new Anywhere search.")


def _encode(value: bytes) -> str:
    return urlsafe_b64encode(value).rstrip(b"=").decode("ascii")


def _decode(part: str) -> bytes:
    if _TOKEN_PART.fullmatch(part) is None:
        raise ValueError("invalid token encoding")
    result = urlsafe_b64decode(part + "=" * (-len(part) % 4))
    if _encode(result) != part:
        raise ValueError("noncanonical token encoding")
    return result


def _mac(payload: bytes, subject: str, key: SecretStr) -> bytes:
    owner = subject.encode()
    return digest(
        key.get_secret_value().encode(),
        _CONTEXT + len(owner).to_bytes(4) + owner + payload,
        "sha256",
    )


def sign_report(state: ReportState, subject: str, key: SecretStr) -> str:
    payload = state.model_dump_json().encode()
    token = f"{_encode(payload)}.{_encode(_mac(payload, subject, key))}"
    if len(token) > _MAX_TOKEN_SIZE:
        raise ValueError("report token exceeds size limit")
    return token


def verify_report(token: str, subject: str, key: SecretStr, now: datetime) -> ReportState:
    if len(token) > _MAX_TOKEN_SIZE:
        raise invalid_report()
    try:
        encoded_payload, encoded_mac = token.split(".")
        payload, mac = _decode(encoded_payload), _decode(encoded_mac)
    except (Error, ValueError):
        raise invalid_report() from None
    if not compare_digest(mac, _mac(payload, subject, key)):
        raise invalid_report()
    try:
        state = ReportState.model_validate_json(payload)
    except ValidationError:
        raise invalid_report() from None
    if (
        not state.issued_at <= now < state.expires_at
        or state.expires_at - state.issued_at != _LIFETIME
    ):
        raise invalid_report()
    return state
