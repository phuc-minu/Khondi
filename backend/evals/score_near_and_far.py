"""Score a complete T0046 comparison against manually collected whole-stay USD prices."""

import argparse
import json
import sys
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from statistics import median

from pydantic import BaseModel, ConfigDict, Field, TypeAdapter

from evals.near_and_far import PAIRS, TRIPS, Row, shared
from khondi_api.estimates.anywhere_routes import check_list
from khondi_api.estimates.schemas import destination_key

type Key = tuple[str, str]


class Price(BaseModel):
    model_config = ConfigDict(extra="forbid")
    trip: str
    place: str
    results: int = Field(strict=True, ge=0, le=10)
    usd: Decimal | None = Field(default=None, gt=0, allow_inf_nan=False)


def score(rows: list[Row], prices: list[Price]) -> dict[str, object]:
    if [(r.trip, r.version) for r in rows] != [(name, p.version) for name, p in PAIRS]:
        raise ValueError("Incomplete or reordered run")
    references = {(p.trip, destination_key(p.place)): p for p in prices}
    if len(references) != len(prices) or sorted(references) != shared(rows):
        raise ValueError("Supply exactly one observation per shared place")
    costs: dict[tuple[Key, bool], list[int]] = defaultdict(list)
    family = 0
    usable = 0
    times = []
    for row in rows:
        trip = TRIPS[row.trip]
        if row.new:
            times.append(row.seconds)
        if row.listing is None:
            continue
        check_list(
            row.listing, trip, destination_key(trip.destination) if trip.destination else None
        )
        if row.new and row.seconds <= 4.7:
            usable += 1
        for opt in row.listing.options:
            key = (row.trip, destination_key(opt.destination))
            costs[key, row.new].append(opt.amounts.lodging)
            if row.new and row.trip == "detroit" and opt.amounts.total() > trip.budget_usd * 100:
                family += 1

    averages_by_place = {k: Fraction(sum(v), len(v)) for k, v in costs.items()}
    gaps: dict[bool, list[Fraction]] = {False: [], True: []}
    low = high = 0
    places = []
    middles: dict[Key, Fraction] = {}
    for key, price in references.items():
        averages = [averages_by_place[key, v] for v in (False, True)]
        item: dict[str, object] = {
            **price.model_dump(mode="json"),
            "average_usd": [float(a / 100) for a in averages],
        }
        places.append(item)
        if price.results < 7:
            continue
        if price.usd is None:
            raise ValueError("Missing middle price")
        middle = Fraction(price.usd) * 100
        relative = [abs(a - middle) / middle for a in averages]
        item["gap_pct"] = [float(g * 100) for g in relative]
        if key[0] == "detroit":
            continue
        middles[key] = middle
        low += middle < 30000
        high += middle > 50000
        for version, gap in zip((False, True), relative, strict=True):
            gaps[version].append(gap)

    def fits(new: bool) -> tuple[int, int, int, Fraction]:
        priced = affordable = false = 0
        worst = Fraction(0)
        for row in rows:
            if row.new != new or row.listing is None:
                continue
            budget = TRIPS[row.trip].budget_usd * 100
            for option in row.listing.options:
                key = (row.trip, destination_key(option.destination))
                if key not in middles:
                    continue
                priced += 1
                other = option.amounts.total() - option.amounts.lodging
                if other + averages_by_place[key, new] <= budget:
                    affordable += 1
                    if other + middles[key] > budget:
                        false += 1
                        worst = max(worst, (other + middles[key] - budget) / budget)
        return priced, affordable, false, worst

    old, new = fits(False), fits(True)
    n = len(middles)
    close = sum(g <= Fraction(1, 4) for g in gaps[True])
    far = sum(g > Fraction(35, 100) for g in gaps[True])
    medians = [median(gaps[v]) for v in (False, True)] if n else []
    sufficient = n >= 8 and low >= 2 and high >= 2 and old[1] + new[1] > 0
    rules = {
        "within_25": bool(n and close * 5 >= 4 * n),
        "within_35": bool(n and not far),
        "better": bool(n and medians[1] < medians[0]),
        "false_share": bool(n and new[2] * old[0] <= old[2] * new[0]),
        "overage": new[3] <= Fraction(1, 10),
        "usable": usable == 14,
        "family": family == 10,
    }
    return {
        "order": ["main", "candidate"],
        "places": places,
        "scored": n,
        "below_150": low,
        "above_250": high,
        "within_25": close,
        "outside_35": far,
        "median_gap_pct": [float(m * 100) for m in medians],
        "fits": [
            dict(
                priced=p,
                affordable=a,
                false=f,
                false_pct=100 * f / p if p else None,
                max_overage_pct=float(w * 100),
            )
            for p, a, f, w in (old, new)
        ],
        "usable": usable,
        "new_seconds": times,
        "detroit_over": family,
        "rules": rules,
        "verdict": "inconclusive" if not sufficient else "pass" if all(rules.values()) else "fail",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    parser.add_argument("prices", type=Path)
    args = parser.parse_args()
    rows = [
        Row.model_validate_json(line)
        for line in (args.directory / "results.jsonl").read_bytes().splitlines()
    ]
    prices: list[Price] = TypeAdapter(list[Price]).validate_json(args.prices.read_bytes())
    printout = json.dumps(score(rows, prices), indent=2)

    sys.stdout.write(printout + "\n")
