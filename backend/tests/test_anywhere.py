import asyncio
import json
from uuid import uuid4

import pytest
from pydantic import ValidationError

from khondi_api.estimates.anywhere import AnywhereList, DetailSelection
from khondi_api.estimates.fixture import FixtureEstimateProvider
from khondi_api.estimates.schemas import EstimateInput, ProviderSuccess


def sample() -> ProviderSuccess:
    trip = EstimateInput.model_validate(
        dict(
            origin="Seattle",
            start_date="2027-03-01",
            end_date="2027-03-04",
            adults=2,
            children=0,
            budget_usd=3000,
        )
    )
    result = asyncio.run(FixtureEstimateProvider().estimate(trip))
    assert isinstance(result, ProviderSuccess)
    return result


def test_compact_list_and_matching_detail() -> None:
    full = sample().estimate
    listing = AnywhereList.from_estimate(full)
    raw = listing.model_dump_json()
    assert "breakdown" not in raw and "explanation" not in raw
    assert "total" not in raw and "status" not in raw
    assert raw.index("amounts") < raw.index("reason")
    report_id = uuid4()
    report = AnywhereList.model_validate_json(raw).report(report_id, 300_000)
    assert report.report_id == report_id
    assert report.version == "anywhere-v1"
    assert "amounts" not in report.model_dump_json()
    cards = report.options
    assert len(cards) == 5
    assert cards[0].total_cents == 300_000
    assert cards[0].status == "on"
    assert {card.status for card in cards} == {"on", "under", "over"}
    distances = [abs(card.difference_cents) for card in cards]
    assert distances == sorted(distances)
    for card in cards:
        detail = full.options[card.option_index]
        assert card.destination == detail.destination
        assert card.total_cents == sum(int(line.amount_usd * 100) for line in detail.lines)
        assert card.difference_cents == 300_000 - card.total_cents
        listing.options[card.option_index].check_detail(detail)


def test_detail_must_match_each_amount_even_when_total_matches() -> None:
    detail = sample().estimate.options[0]
    option = AnywhereList.from_estimate(sample().estimate).options[0]
    with pytest.raises(ValueError, match="destination"):
        option.check_detail(detail.model_copy(update={"destination": "Paris"}))
    changed = detail.model_copy(deep=True)
    changed.lines[0].amount_usd += 1
    changed.lines[0].breakdown[0].amount_usd += 1
    changed.lines[1].amount_usd -= 1
    changed.lines[1].breakdown[0].amount_usd -= 1
    with pytest.raises(ValueError, match="amounts"):
        option.check_detail(changed)


@pytest.mark.parametrize("value", [-1, 1.5, True, "100", 100_000_001])
def test_invalid_cents(value: object) -> None:
    data = json.loads(AnywhereList.from_estimate(sample().estimate).model_dump_json())
    data["options"][0]["amounts"]["Flights"] = value
    with pytest.raises(ValidationError):
        AnywhereList.model_validate(data)


def test_invalid_list() -> None:
    listing = AnywhereList.from_estimate(sample().estimate)
    with pytest.raises(ValueError, match="limit"):
        listing.report(uuid4(), 10_000)
    data = json.loads(listing.model_dump_json())
    with pytest.raises(ValidationError):
        AnywhereList.model_validate({**data, "currency": "EUR"})
    options = data["options"]
    with pytest.raises(ValidationError):
        AnywhereList.model_validate({**data, "options": options[:4]})
    with pytest.raises(ValidationError):
        AnywhereList.model_validate({**data, "options": options + [options[0]]})
    del options[0]["amounts"]["Flights"]
    with pytest.raises(ValidationError):
        AnywhereList.model_validate(data)
    options[0]["amounts"]["Flights"] = 100
    options[1]["destination"] = " NEW  ORLEANS "
    with pytest.raises(ValidationError, match="distinct"):
        AnywhereList.model_validate(data)


def test_selection_uses_original_index_and_disallows_client_prices() -> None:
    listing = AnywhereList.from_estimate(sample().estimate)
    report = listing.report(uuid4(), 320_000)
    first = report.options[0]
    selection = DetailSelection(report_token="signed-report", option_index=first.option_index)
    assert selection.option_index != 0
    assert listing.options[selection.option_index].destination == first.destination
    for index in (-1, 5, True, "0"):
        with pytest.raises(ValidationError):
            DetailSelection.model_validate({"report_token": "signed-report", "option_index": index})
    with pytest.raises(ValidationError):
        DetailSelection.model_validate({**selection.model_dump(), "total_cents": 1})
