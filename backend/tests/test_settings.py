import pytest
from pydantic import ValidationError

from khondi_api.settings import Settings, WorkerSettings


def valid_environment() -> dict[str, str]:
    return {
        "ENVIRONMENT": "ci",
        "DATABASE_URL": "postgresql://user:pass@db:5432/app",
        "REDIS_URL": "redis://db:6379/0",
    }


def test_settings_parse_valid_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    for name, value in valid_environment().items():
        monkeypatch.setenv(name, value)
    settings = Settings()  # type: ignore[call-arg]  # fields are supplied from the test environment
    assert settings.database_dsn.scheme == "postgresql"
    assert settings.redis_dsn.scheme == "redis"


@pytest.mark.parametrize("model", [None, "", "  "])
@pytest.mark.parametrize("vendor", ["anthropic", "openai"])
def test_paid_provider_requires_model(
    monkeypatch: pytest.MonkeyPatch, model: str | None, vendor: str
) -> None:
    for name, value in valid_environment().items():
        monkeypatch.setenv(name, value)
    monkeypatch.setenv("ESTIMATE_PROVIDER", vendor)
    if model is None:
        monkeypatch.delenv("ESTIMATE_MODEL", raising=False)
    else:
        monkeypatch.setenv("ESTIMATE_MODEL", model)
    with pytest.raises(ValidationError, match="ESTIMATE_MODEL"):
        Settings()  # type: ignore[call-arg]  # fields are supplied from the test environment


@pytest.mark.parametrize(
    ("vendor", "model"), [("anthropic", "claude-sonnet-5-5"), ("openai", "gpt-6-luna")]
)
def test_paid_provider_cannot_run_with_unpriced_usage(
    monkeypatch: pytest.MonkeyPatch, vendor: str, model: str
) -> None:
    for name, value in valid_environment().items():
        monkeypatch.setenv(name, value)
    monkeypatch.setenv("ESTIMATE_PROVIDER", vendor)
    monkeypatch.setenv("ESTIMATE_MODEL", model)
    monkeypatch.setenv("ESTIMATE_PRICE_INPUT_PER_MTOK_USD", "0")
    monkeypatch.setenv("ESTIMATE_PRICE_OUTPUT_PER_MTOK_USD", "1")
    with pytest.raises(ValidationError, match="ESTIMATE_PRICE"):
        Settings()  # type: ignore[call-arg]  # fields are supplied from the test environment


def test_haiku_estimate_model_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    for name, value in valid_environment().items():
        monkeypatch.setenv(name, value)
    monkeypatch.setenv("ESTIMATE_PROVIDER", "anthropic")
    monkeypatch.setenv("ESTIMATE_MODEL", "Claude-Haiku-5-5")
    monkeypatch.setenv("ESTIMATE_PRICE_INPUT_PER_MTOK_USD", "1")
    monkeypatch.setenv("ESTIMATE_PRICE_OUTPUT_PER_MTOK_USD", "1")
    with pytest.raises(ValidationError, match="ESTIMATE_MODEL cannot be a Haiku model"):
        Settings.model_validate({})


def test_settings_missing_variable_names_it(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("ENVIRONMENT", raising=False)
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("REDIS_URL", raising=False)
    with pytest.raises(ValidationError) as error:
        Settings()  # type: ignore[call-arg]  # fields are intentionally omitted for validation
    assert "ENVIRONMENT" in str(error.value)
    assert "DATABASE_URL" in str(error.value)
    assert "REDIS_URL" not in str(error.value)


@pytest.mark.parametrize("url", [None, ""])
def test_redis_required_only_for_diagnostics(
    monkeypatch: pytest.MonkeyPatch, url: str | None
) -> None:
    for name, value in valid_environment().items():
        monkeypatch.setenv(name, value)
    if url is None:
        monkeypatch.delenv("REDIS_URL")
    else:
        monkeypatch.setenv("REDIS_URL", url)
    monkeypatch.setenv("DIAGNOSTICS_ENABLED", "false")
    assert Settings.model_validate({}).REDIS_URL is None
    monkeypatch.setenv("DIAGNOSTICS_ENABLED", "true")
    with pytest.raises(ValidationError, match="REDIS_URL"):
        Settings.model_validate({})


def test_settings_invalid_secret_does_not_echo_value(monkeypatch: pytest.MonkeyPatch) -> None:
    secret = "notaurl-SUPERSECRET"
    monkeypatch.setenv("ENVIRONMENT", "ci")
    monkeypatch.setenv("DATABASE_URL", secret)
    monkeypatch.setenv("REDIS_URL", "redis://db:6379/0")
    settings = Settings()  # type: ignore[call-arg]  # fields are supplied from the test environment
    with pytest.raises(ValueError, match="DATABASE_URL") as error:
        settings.database_dsn
    assert secret not in str(error.value)


@pytest.mark.parametrize("settings_class", [Settings, WorkerSettings])
@pytest.mark.parametrize(
    ("value", "expected"),
    [("", None), ("http://otel-collector:4318", "http://otel-collector:4318/")],
)
def test_otlp_endpoint_left_empty_means_no_export(
    monkeypatch: pytest.MonkeyPatch,
    settings_class: type[Settings] | type[WorkerSettings],
    value: str,
    expected: str | None,
) -> None:
    # Compose passes `${OTEL_EXPORTER_OTLP_ENDPOINT:-}` as an empty string when .env leaves it out.
    for name, setting in valid_environment().items():
        monkeypatch.setenv(name, setting)
    monkeypatch.setenv("OTEL_EXPORTER_OTLP_ENDPOINT", value)
    endpoint = settings_class().OTEL_EXPORTER_OTLP_ENDPOINT  # type: ignore[call-arg]  # fields are supplied from the test environment
    assert (None if endpoint is None else str(endpoint)) == expected
