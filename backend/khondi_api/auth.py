import hmac
from dataclasses import dataclass
from typing import Annotated, Literal

import jwt
from fastapi import Depends, Request
from pydantic import BaseModel, Field, ValidationError

from khondi_api.estimates.attempt import Attempt, EstimateError, track_attempt
from khondi_api.settings import Settings, get_settings


@dataclass(frozen=True)
class VerifiedAccount:
    subject: str


class SessionClaims(BaseModel):
    sub: str = Field(min_length=1)
    sid: str = Field(min_length=1)
    azp: str
    exp: int = Field(strict=True)
    nbf: int = Field(strict=True)
    sts: Literal["active"] | None = None


async def verify_session(
    request: Request,
    settings: Annotated[Settings, Depends(get_settings)],
) -> VerifiedAccount:
    key = settings.CLERK_JWT_KEY
    if not key or not settings.CLERK_AUTHORIZED_PARTIES:
        raise EstimateError(503, "auth_not_configured", "Sign-in verification is not configured.")
    denied = EstimateError(401, "unauthenticated", "A valid session is required.")
    headers = request.headers.getlist("authorization")
    if len(headers) != 1:
        raise denied
    scheme, _, token = headers[0].partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise denied
    try:
        claims = SessionClaims.model_validate(
            jwt.decode(token, key.get_secret_value(), algorithms=["RS256"], leeway=5)
        )
    except (jwt.PyJWTError, ValidationError, TypeError, OverflowError):
        raise denied from None
    if not claims.sub.strip() or claims.azp not in {
        str(party).removesuffix("/") for party in settings.CLERK_AUTHORIZED_PARTIES
    }:
        raise denied
    return VerifiedAccount(claims.sub)


async def verify_account(
    request: Request,
    settings: Annotated[Settings, Depends(get_settings)],
    attempt: Annotated[Attempt, Depends(track_attempt)],
) -> VerifiedAccount:
    account = await verify_session(request, settings)
    hash_key = settings.ACCOUNT_LOG_HASH_KEY
    if hash_key:
        attempt.account = hmac.digest(
            hash_key.get_secret_value().encode(), account.subject.encode(), "sha256"
        ).hex()
    return account
