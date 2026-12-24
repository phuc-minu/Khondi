import asyncio

import pytest

from khondi_api.estimates.attempt import Attempt, EstimateError
from khondi_api.estimates.schemas import EstimateInput, ProviderFailure, ProviderUsage
from khondi_api.estimates.service import generate
from khondi_api.settings import Settings


@pytest.mark.parametrize("vendor", ["openai", "anthropic"])
@pytest.mark.parametrize("destination", [None, "Tokyo"])
@pytest.mark.parametrize("retry", [False, True])
@pytest.mark.parametrize("failure", [TimeoutError, asyncio.CancelledError, ConnectionResetError])
def test_unreported_spend(
    vendor: str, destination: str | None, retry: bool, failure: type[BaseException]
) -> None:
    settings = Settings.model_validate(
        dict(
            ENVIRONMENT="ci",
            DATABASE_URL="unused",
            REDIS_URL="unused",
            ESTIMATE_PROVIDER=vendor,
            ESTIMATE_MODEL="test",
            ESTIMATE_PRICE_INPUT_PER_MTOK_USD=1,
            ESTIMATE_PRICE_OUTPUT_PER_MTOK_USD=1,
        )
    )
    trip = EstimateInput.model_validate(
        dict(
            origin="Seattle",
            destination=destination,
            start_date="2027-03-01",
            end_date="2027-03-04",
            adults=2,
            children=0,
            budget_usd=3000,
        )
    )
    attempt = Attempt()

    class InterruptedProvider:
        calls = 0

        async def estimate(self, request: EstimateInput) -> ProviderFailure:
            self.calls += 1
            if retry and self.calls == 1:
                usage = ProviderUsage(
                    model="test",
                    prompt_version="test",
                    input_tokens=10,
                    output_tokens=25,
                    latency_ms=1,
                )
                return ProviderFailure(kind="invalid_output", usage=usage)
            if failure is asyncio.CancelledError:
                task = asyncio.current_task()
                assert task is not None
                task.cancel()
                await asyncio.sleep(0)
            raise failure()

    provider = InterruptedProvider()
    with pytest.raises(EstimateError if failure is TimeoutError else failure):
        asyncio.run(generate(provider, trip, settings, attempt))
    assert provider.calls == 1 + int(retry)
    assert attempt.cost_microdollars == 13_500 + (35 if retry else 0)
