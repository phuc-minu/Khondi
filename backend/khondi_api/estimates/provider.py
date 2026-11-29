from abc import abstractmethod
from typing import Protocol

from pydantic import ValidationError

from khondi_api.estimates.schemas import EstimateInput, ProviderEstimate, ProviderResult


class EstimateProvider(Protocol):
    @abstractmethod
    async def estimate(self, request: EstimateInput) -> ProviderResult:
        """Return a validated estimate or a typed provider failure."""


def parse_provider_output(raw: str) -> ProviderEstimate | None:
    try:
        return ProviderEstimate.model_validate_json(raw)
    except ValidationError:
        return None
