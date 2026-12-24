from decimal import Decimal
from functools import lru_cache
from hmac import compare_digest
from typing import Annotated, Literal, Self

from pydantic import (
    AnyHttpUrl,
    BeforeValidator,
    Field,
    PostgresDsn,
    RedisDsn,
    SecretStr,
    model_validator,
)
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict

# Compose passes an optional variable that .env leaves out as an empty string, not as unset.
OptionalUrl = Annotated[AnyHttpUrl | None, BeforeValidator(lambda value: value or None)]
OptionalSecret = Annotated[SecretStr | None, BeforeValidator(lambda value: value or None)]


def split_parties(value: object) -> object:
    if isinstance(value, str):
        return [party.strip() for party in value.split(",") if party.strip()]
    return value


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=None, case_sensitive=True, hide_input_in_errors=True)

    PORT: int = 8000
    ENVIRONMENT: Literal["local", "ci", "dev"]
    DATABASE_URL: SecretStr
    REDIS_URL: OptionalSecret = None
    DIAGNOSTICS_ENABLED: bool = False
    OTEL_EXPORTER_OTLP_ENDPOINT: OptionalUrl = None
    CLERK_JWT_KEY: OptionalSecret = None
    CLERK_AUTHORIZED_PARTIES: Annotated[
        list[AnyHttpUrl], NoDecode, BeforeValidator(split_parties)
    ] = Field(default_factory=list)
    ACCOUNT_LOG_HASH_KEY: OptionalSecret = None
    REPORT_SIGNING_KEY: OptionalSecret = None
    ESTIMATE_PROVIDER: Literal["fixture", "anthropic", "openai"] = "fixture"
    ESTIMATE_MODEL: Annotated[str | None, BeforeValidator(lambda value: value or None)] = None
    ESTIMATE_EFFORT: Literal["low", "medium", "high"] = "low"
    ESTIMATE_DAILY_LIMIT: int = Field(default=20, gt=0)
    ESTIMATE_MONTHLY_CAP_USD: Decimal = Field(default=Decimal(20), ge=0, allow_inf_nan=False)
    ESTIMATE_PRICE_INPUT_PER_MTOK_USD: Decimal = Field(
        default=Decimal(0), ge=0, allow_inf_nan=False
    )
    ESTIMATE_PRICE_OUTPUT_PER_MTOK_USD: Decimal = Field(
        default=Decimal(0), ge=0, allow_inf_nan=False
    )
    ESTIMATE_MAX_INPUT_TOKENS: int = Field(default=5500, gt=0)
    ESTIMATE_MAX_OUTPUT_TOKENS: int = Field(default=8000, gt=0)

    @model_validator(mode="after")
    def validate_report_signing_key(self) -> Self:
        if self.REPORT_SIGNING_KEY is None:
            return self
        key = self.REPORT_SIGNING_KEY.get_secret_value().encode()
        account_key = self.ACCOUNT_LOG_HASH_KEY
        if len(key) < 32 or (
            account_key is not None and compare_digest(key, account_key.get_secret_value().encode())
        ):
            raise ValueError("REPORT_SIGNING_KEY needs at least 32 bytes and must be dedicated")
        return self

    @model_validator(mode="after")
    def validate_paid_provider(self) -> Self:
        if self.ESTIMATE_MODEL is not None and "haiku" in self.ESTIMATE_MODEL.casefold():
            raise ValueError("ESTIMATE_MODEL cannot be a Haiku model")
        if self.ESTIMATE_PROVIDER != "fixture":
            if self.ESTIMATE_MODEL is None or not self.ESTIMATE_MODEL.strip():
                raise ValueError(
                    f"ESTIMATE_MODEL is required for the {self.ESTIMATE_PROVIDER} estimate provider"
                )
            if (
                min(self.ESTIMATE_PRICE_INPUT_PER_MTOK_USD, self.ESTIMATE_PRICE_OUTPUT_PER_MTOK_USD)
                <= 0
            ):
                raise ValueError(
                    f"Both ESTIMATE_PRICE settings must be positive for {self.ESTIMATE_PROVIDER}"
                )
        return self

    @model_validator(mode="after")
    def validate_queue(self) -> Self:
        if self.DIAGNOSTICS_ENABLED and self.REDIS_URL is None:
            raise ValueError("REDIS_URL is required when diagnostics are enabled")
        return self

    @property
    def database_dsn(self) -> PostgresDsn:
        try:
            return PostgresDsn(self.DATABASE_URL.get_secret_value())
        except ValueError:
            raise ValueError("DATABASE_URL must be a valid PostgreSQL URL") from None

    @property
    def redis_dsn(self) -> RedisDsn:
        if self.REDIS_URL is None:
            raise ValueError("REDIS_URL is not configured")
        try:
            return RedisDsn(self.REDIS_URL.get_secret_value())
        except ValueError:
            raise ValueError("REDIS_URL must be a valid Redis URL") from None


class MigrationSettings(BaseSettings):
    """Settings for the one-off migrate job, which connects as the schema owner (P6)."""

    model_config = SettingsConfigDict(env_file=None, case_sensitive=True, hide_input_in_errors=True)

    ENVIRONMENT: Literal["local", "ci", "dev"]
    MIGRATIONS_DATABASE_URL: SecretStr

    @property
    def migrations_dsn(self) -> PostgresDsn:
        try:
            return PostgresDsn(self.MIGRATIONS_DATABASE_URL.get_secret_value())
        except ValueError:
            raise ValueError("MIGRATIONS_DATABASE_URL must be a valid PostgreSQL URL") from None


class WorkerSettings(BaseSettings):
    """Settings for the Arq worker; no job reads the database yet, so it needs only Redis."""

    model_config = SettingsConfigDict(env_file=None, case_sensitive=True, hide_input_in_errors=True)

    ENVIRONMENT: Literal["local", "ci", "dev"]
    REDIS_URL: SecretStr
    OTEL_EXPORTER_OTLP_ENDPOINT: OptionalUrl = None

    @property
    def redis_dsn(self) -> RedisDsn:
        try:
            return RedisDsn(self.REDIS_URL.get_secret_value())
        except ValueError:
            raise ValueError("REDIS_URL must be a valid Redis URL") from None


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]  # pydantic-settings reads required fields from env
