import asyncio
from decimal import Decimal

from evals.estimate_comparison import (
    MODELS,
    Candidate,
    ComparisonCase,
    Prices,
    choose_model,
    compare,
    load_suite,
)
from khondi_api.estimates.schemas import EstimateInput, ProviderFailure, ProviderResult


def test_selection_requires_completed_valid_plausible_results_without_legitimate_refusals() -> None:
    haiku = Candidate(MODELS[0], valid=20, lines=120, plausible=113, observed_cost=Decimal("100"))
    sonnet = Candidate(MODELS[1], valid=20, lines=120, plausible=114, observed_cost=Decimal("200"))
    opus = Candidate(MODELS[2], valid=20, lines=120, plausible=120, observed_cost=Decimal("300"))
    assert choose_model([haiku, opus, sonnet], 20) == sonnet.model
    sonnet.legitimate_refusals = 1
    assert choose_model([haiku, opus, sonnet], 20) == opus.model
    opus.valid = 19
    assert choose_model([haiku, opus, sonnet], 20) is None


def test_comparison_stops_before_next_call_could_exceed_five_dollars() -> None:
    suite = load_suite()
    prices = dict.fromkeys(MODELS, Prices(Decimal("2000"), Decimal("1500")))
    calls: list[tuple[str, str]] = []

    async def synthetic(model: str, case: ComparisonCase) -> list[ProviderResult]:
        calls.append((model, case.id))
        assert isinstance(case.trip, EstimateInput)
        return [ProviderFailure(kind="timeout", usage=None, unreported_attempts=2)]

    results, stopped = asyncio.run(compare(suite, prices, 400, 800, synthetic))
    assert stopped
    assert calls == [(MODELS[0], suite.cases[0].id)]
    assert results[0].accounted_cost == 4_000_000
    assert results[0].observed_cost == 0
    assert choose_model(results, len(suite.cases)) is None


def test_case_data_covers_spec_extremes() -> None:
    suite = load_suite()
    assert len(suite.cases) == len({case.id for case in suite.cases}) == 20
    assert {(case.trip.end_date - case.trip.start_date).days for case in suite.cases} >= {1, 14}
    assert {case.trip.adults for case in suite.cases} == set(range(1, 9))
    assert any(not case.legitimate for case in suite.cases)
    assert {case.trip.origin for case in suite.cases} >= {
        "MSY",
        "Chicago",
        "San Francisco Bay Area",
        "Anchorage",
        "Honolulu",
    }
