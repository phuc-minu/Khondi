from decimal import Decimal

import pytest

from evals.near_and_far import PAIRS, Row, shared
from evals.score_near_and_far import Price, score
from khondi_api.estimates.anywhere_provider import COUNTRY_LIST, LIST


def sample(
    *,
    gaps: tuple[int, ...] = (35, 35, 25, 25, 25, 25, 25, 25, 25, 25),
    other: int = 100,
    old_other: int = 100,
    old_gap: int = 40,
) -> tuple[list[Row], list[Price]]:
    rows = []
    prices = []
    for name, prompt in PAIRS:
        new = prompt in (LIST, COUNTRY_LIST)
        options = []
        for i in range(5):
            j = i + (5 if name == "miami" else 0)
            usd = 200 if j < 2 else 600 if j < 4 else 400
            lodging = usd * (100 - (gaps[j] if new else old_gap))
            options.append(
                dict(
                    destination=f"Place {i}",
                    reason="Museums",
                    amounts={
                        "Flights": 0,
                        "Lodging": lodging,
                        "Food": 10000,
                        "Activities": 0,
                        "Local transport": 0,
                        "Other": ((other if new else old_other) - 100) * 100,
                    },
                )
            )
        rows.append(
            Row.model_validate(
                dict(
                    trip=name,
                    version=prompt.version,
                    seconds=4.7,
                    listing=dict(currency="USD", options=options),
                )
            )
        )
    for name, place in shared(rows):
        index = int(place[-1])
        usd = (200 if index < 2 else 600) if name == "ny" and index < 4 else 400
        prices.append(
            Price(trip=name, place=place, results=6 if name == "morocco" else 7, usd=Decimal(usd))
        )
    return rows, prices


def test_inclusive_limits() -> None:
    rows, prices = sample()
    result = score(rows, prices)
    assert result["verdict"] == "pass"
    assert result["within_25"] == 8 and result["outside_35"] == 0
    assert result["median_gap_pct"] == [40, 25]
    assert result["scored"] == 10 and result["detroit_over"] == 10
    assert result["usable"] == 14
    assert result["below_150"] == result["above_250"] == 2
    assert score(*sample(other=590, old_other=590))["verdict"] == "pass"


@pytest.mark.parametrize(
    "rule",
    ["within_25", "within_35", "better", "false_share", "overage", "usable", "family", "missing"],
)
def test_failure(rule: str) -> None:
    rows, prices = sample()
    if rule == "within_25":
        rows, prices = sample(gaps=(26,) * 3 + (25,) * 7)
    elif rule == "within_35":
        rows, prices = sample(gaps=(-36,) + (25,) * 9)
    elif rule == "better":
        rows, prices = sample(old_gap=25)
    elif rule == "false_share":
        rows, prices = sample(other=590)
    elif rule == "overage":
        rows, prices = sample(other=591, old_other=591)
    elif rule == "usable":
        rows[1].seconds = 4.701
    elif rule == "missing":
        rows[1].listing = None
        rule = "usable"
    else:
        rows[-2].listing = None
    result = score(rows, prices)
    assert result["verdict"] == "fail"
    assert isinstance(result["rules"], dict) and not result["rules"][rule]


def test_evidence_limits() -> None:
    rows, prices = sample(gaps=(35,) + (25,) * 9)
    assert score(*sample(other=2000, old_other=2000))["verdict"] == "inconclusive"
    expensive = next(p for p in prices if p.usd == 600)
    expensive.usd = Decimal(500)
    assert score(rows, prices)["verdict"] == "inconclusive"
    expensive.usd = Decimal(600)
    cheap = next(p for p in prices if p.usd == 200)
    cheap.usd = Decimal(300)
    assert score(rows, prices)["verdict"] == "inconclusive"
    cheap.usd = Decimal(200)
    miami = [p for p in prices if p.trip == "miami"]
    for price in miami[:2]:
        price.results = 6
    assert score(rows, prices)["verdict"] == "pass"
    miami[2].results = 6
    assert score(rows, prices)["verdict"] == "inconclusive"
    with pytest.raises(ValueError):
        score(rows, prices[:-1])
    with pytest.raises(ValueError):
        score(rows[:-1], prices)


def test_version_denominators_and_average() -> None:
    rows, prices = sample(other=590, old_other=590)
    listing = rows[1].listing
    assert listing is not None
    listing.options[0].destination = "Not shared"
    # Change one of four observations. Only the average is within 25%.
    listing.options[2].amounts = listing.options[2].amounts.model_copy(update={"lodging": 80000})
    result = score(rows, prices)
    fits = result["fits"]
    assert isinstance(fits, list)
    assert [f["priced"] for f in fits] == [40, 39]
    assert [f["false"] for f in fits] == [20, 20]
    assert result["verdict"] == "fail"
    places = result["places"]
    assert isinstance(places, list)
    place = next(p for p in places if p["trip"] == "ny" and p["place"] == "place 2")
    assert place["average_usd"] == [360, 537.5]
