import asyncio
from decimal import Decimal

import pytest
from test_settings import valid_environment

from evals.estimate_comparison import (
    MODELS,
    Candidate,
    ComparisonCase,
    Model,
    Prices,
    choose_model,
    compare,
    load_suite,
    main,
)
from khondi_api.estimates.fixture import FixtureEstimateProvider
from khondi_api.estimates.schemas import EstimateInput, ProviderFailure, ProviderResult
from khondi_api.settings import get_settings


def test_selection_requires_completed_valid_plausible_results_without_legitimate_refusals() -> None:
    luna = Candidate(*MODELS[0], valid=20, lines=120, plausible=113, observed_cost=Decimal("100"))
    sol = Candidate(*MODELS[1], valid=20, lines=120, plausible=120, observed_cost=Decimal("300"))
    sonnet = Candidate(*MODELS[4], valid=20, lines=120, plausible=114, observed_cost=Decimal("200"))
    assert choose_model([luna, sol, sonnet], 20) == MODELS[4]
    sonnet.legitimate_refusals = 1
    assert choose_model([luna, sol, sonnet], 20) == MODELS[1]
    sol.valid = 19
    assert choose_model([luna, sol, sonnet], 20) is None


def test_comparison_stops_before_next_call_could_exceed_five_dollars() -> None:
    suite = load_suite()
    suite.cases = suite.cases[:1]
    prices = dict.fromkeys((MODELS[0], MODELS[4]), Prices(Decimal("2000"), Decimal("1500")))
    calls: list[tuple[Model, str]] = []

    async def synthetic(model: Model, case: ComparisonCase) -> list[ProviderResult]:
        calls.append((model, case.id))
        assert isinstance(case.trip, EstimateInput)
        return [ProviderFailure(kind="timeout", usage=None, unreported_attempts=2)]

    results, stopped = asyncio.run(compare(suite, prices, 400, 800, synthetic))
    assert stopped
    assert calls == [(MODELS[0], suite.cases[0].id)]
    assert results[0].accounted_cost == 4_000_000
    assert results[0].observed_cost == 0
    assert results[1].vendor == "anthropic" and not results[1].latencies
    assert choose_model(results, len(suite.cases)) is None


@pytest.mark.parametrize("include_anthropic", [False, True])
def test_comparison_reports_missing_requested_vendors(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], include_anthropic: bool
) -> None:
    for name, value in valid_environment().items():
        monkeypatch.setenv(name, value)
    monkeypatch.setenv("ESTIMATE_PROVIDER", "fixture")
    monkeypatch.setenv("OPENAI_API_KEY", "")
    monkeypatch.delenv("OPENAI_ADMIN_KEY", raising=False)
    monkeypatch.setenv("ANTHROPIC_API_KEY", "")
    monkeypatch.delenv("ANTHROPIC_AUTH_TOKEN", raising=False)
    get_settings.cache_clear()
    try:
        asyncio.run(main(include_anthropic=include_anthropic))
    finally:
        get_settings.cache_clear()
    report = capsys.readouterr()
    assert "| Vendor | Model |" in report.out
    assert "Skipped **openai** because no credentials were configured." in report.out
    assert ("Skipped **anthropic**" in report.out) == include_anthropic
    assert "No model qualified." in report.out
    assert not report.err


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


def test_comparison_scores_named_options_against_the_existing_bands() -> None:
    suite = load_suite()
    prices = {MODELS[0]: Prices(Decimal("0.10"), Decimal("0.50"))}

    async def replay(model: Model, case: ComparisonCase) -> list[ProviderResult]:
        assert model == MODELS[0]
        return [await FixtureEstimateProvider().estimate(case.trip)]

    (candidate,), stopped = asyncio.run(compare(suite, prices, 5500, 8000, replay))
    assert not stopped
    assert candidate.valid == 20
    assert candidate.lines == 120
    assert 0 < candidate.plausible < candidate.lines
