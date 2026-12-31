"""Offline arithmetic for the T0043 comparison, after blind review."""

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path
from statistics import median
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field, StrictBool

from evals.near_and_far import CURRENT, TRIPS
from khondi_api.estimates.anywhere import AnywhereList
from khondi_api.estimates.anywhere_provider import LIST
from khondi_api.estimates.anywhere_routes import check_list
from khondi_api.estimates.schemas import EstimateInput


class Identified(BaseModel):
    id: str = Field(pattern=r"^[0-9a-f]{32}$")


class Blind(Identified):
    trip: EstimateInput
    options: list[dict[str, object]]


class Key(Identified):
    origin: str
    version: str


class Attempt(Identified):
    outcome: str | None = None
    seconds: float | None = Field(default=None, strict=True, ge=0, allow_inf_nan=False)
    listing: AnywhereList | None = None


class Verdict(Identified):
    model_config = ConfigDict(extra="forbid")
    mix: StrictBool
    affordable_near: StrictBool
    manual_ok: StrictBool


class Result(BaseModel):
    verdict: Verdict
    fits: int
    maximum: int
    over_with_air: int
    seconds: float


def read_rows[T: Identified](root: Path, name: str, schema: type[T]) -> dict[str, T]:
    rows: dict[str, T] = {}
    for line in (root / f"{name}.jsonl").read_text(encoding="utf-8").splitlines():
        item = schema.model_validate_json(line)
        if item.id in rows and name != "attempts":
            raise ValueError(f"Duplicate {name} ID")
        rows[item.id] = item
    return rows


def summarize(prices: list[tuple[int, int]], budget: int, vote: Verdict, seconds: float) -> Result:
    fits = sum(total <= budget for total, _ in prices)
    if (vote.mix and (not vote.affordable_near or fits < 2)) or (vote.affordable_near and not fits):
        raise ValueError(f"Inconsistent judgement for {vote.id}")
    return Result(
        verdict=vote,
        fits=fits,
        maximum=max(total for total, _ in prices),
        over_with_air=max((total for total, air in prices if total > budget and air), default=0),
        seconds=seconds,
    )


def compare(origin: str, old: list[Result], new: list[Result]) -> dict[str, bool]:
    def mixes(group: list[Result]) -> int:
        return sum(r.verdict.mix for r in group)

    checks = {"usable": all(r.seconds <= LIST.seconds and r.verdict.manual_ok for r in new)}
    if origin in ("Chicago", "New York"):
        return checks | {"two mixes": mixes(new) >= 2}
    if origin == "Anchorage":
        return checks | {
            "mixes": mixes(new) >= mixes(old),
            "near": sum(r.verdict.affordable_near for r in new)
            >= sum(r.verdict.affordable_near for r in old),
        }
    if origin == "Detroit":
        checks["all over"] = all(r.fits == 0 for r in new)
    return checks | {
        "lists": sum(r.fits > 0 for r in new) >= sum(r.fits > 0 for r in old),
        "places": sum(r.fits for r in new) >= sum(r.fits for r in old),
        "median": 4 * median(r.maximum for r in new) <= 5 * median(r.maximum for r in old),
        "airfare": max(r.over_with_air for r in new) <= max(r.maximum for r in old),
    }


def score(root: Path) -> dict[str, bool]:
    keys = read_rows(root, "key", Key)
    blind = read_rows(root, "blind", Blind)
    attempts = read_rows(root, "attempts", Attempt)
    votes = read_rows(root, "judgements", Verdict)
    if len(keys) != 36 or not keys.keys() == blind.keys() == attempts.keys() == votes.keys():
        raise ValueError("Expected 36 matching IDs")
    groups: dict[tuple[str, str], list[Result]] = defaultdict(list)
    trips = {t.origin: t for t in TRIPS}
    for label, row in blind.items():
        key, event, vote = keys[label], attempts[label], votes[label]
        trip = trips[key.origin]
        listing = event.listing
        if event.outcome != "accepted" or listing is None or event.seconds is None:
            raise ValueError(f"Missing accepted result for {label}")
        check_list(listing, trip, None)
        budget = trip.budget_usd * 100
        cards = listing.report(uuid4(), budget).options
        options = [listing.options[c.option_index].model_dump() | c.model_dump() for c in cards]
        if row.trip != trip or row.options != options:
            raise ValueError(f"Blind row mismatch for {label}")
        prices = [(c.total_cents, listing.options[c.option_index].amounts.flights) for c in cards]
        groups[key.origin, key.version].append(summarize(prices, budget, vote, event.seconds))
    checks = {}
    gain = 0
    for origin in trips:
        old, new = groups[origin, CURRENT.version], groups[origin, LIST.version]
        if len(old) != 3 or len(new) != 3:
            raise ValueError("Expected three lists per trip and version")
        checks.update({f"{origin} {k}": v for k, v in compare(origin, old, new).items()})
        if origin in ("Chicago", "New York"):
            gain += sum(r.verdict.mix for r in new) - sum(r.verdict.mix for r in old)
    checks["combined gain"] = gain > 0
    return checks


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    results = score(parser.parse_args().directory)
    sys.stdout.write(json.dumps(results, indent=2) + "\n")
    sys.exit(0 if all(results.values()) else 1)
