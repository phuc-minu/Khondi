"""Synthetic T0043 comparisons, including all threshold boundaries."""

import asyncio
import json
from pathlib import Path

import pytest

from evals.near_and_far import Comparison, paid_directory
from evals.score_near_and_far import Result, Verdict, compare, score, summarize
from khondi_api.estimates.anywhere_provider import LIST


def test_paid_directory(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    first = tmp_path / ".khondi" / "T0043" / "live"
    with pytest.raises(ValueError, match="protected"):
        Comparison(first)
    first.mkdir(parents=True)
    (first / "key.jsonl").write_text("original")
    assert paid_directory() == first.parent / "live-v2"
    run = Comparison(paid_directory())
    asyncio.run(run.run())
    with pytest.raises(FileExistsError):
        Comparison(paid_directory())
    with pytest.raises(FileExistsError):
        asyncio.run(run.run())
    assert list(first.iterdir()) == [first / "key.jsonl"]
    assert (first / "key.jsonl").read_text() == "original"


def result(
    fits: int = 0,
    maximum: int = 100,
    air: int = 0,
    *,
    mix: bool = False,
    near: bool = False,
    seconds: float = 4.7,
    ok: bool = True,
) -> Result:
    return Result(
        verdict=Verdict(id="a" * 32, mix=mix, affordable_near=near or mix, manual_ok=ok),
        fits=fits,
        maximum=maximum,
        over_with_air=air,
        seconds=seconds,
    )


def test_exact_budget() -> None:
    prices = [(99, 0), (100, 1), (101, 1), (102, 0), (103, 0)]
    summary = summarize(prices, 100, result().verdict, 4.7)
    assert (summary.fits, summary.over_with_air, summary.maximum) == (2, 101, 103)
    with pytest.raises(ValueError, match="Inconsistent"):
        summarize(prices, 99, result(mix=True).verdict, 4.7)


def test_tight_thresholds() -> None:
    old = [result(2), result(1), result(maximum=120)]
    new = [result(1, 125, 120), result(2, 125), result()]
    assert all(compare("Houston", old, new).values())
    assert not compare("Houston", old, [result(3), result(), result()])["lists"]
    assert not compare("Miami", old, [result(1), result(1), result()])["places"]
    assert not compare("Miami", old, [result(maximum=126)] * 2 + [new[2]])["median"]
    assert not compare("Houston", old, [result(1, 125, 121), *new[1:]])["airfare"]
    assert not compare("Detroit", old, new)["all over"]
    assert all(compare("Detroit", [result()] * 3, [result()] * 3).values())


def test_hand_counts_and_deadline() -> None:
    mixed, near, other = result(2, mix=True), result(1, near=True), result()
    old = [mixed, near, other]
    assert all(compare("Anchorage", old, old).values())
    assert not compare("Anchorage", old, [near] * 3)["mixes"]
    assert not compare("Anchorage", old, [mixed, other, other])["near"]
    for city in ("Chicago", "New York"):
        assert all(compare(city, old, [mixed, mixed, other]).values())
        assert not compare(city, old, old)["two mixes"]
    for bad in (result(seconds=4.701), result(ok=False)):
        assert not compare("Miami", old, [mixed, near, bad])["usable"]


def test_saved_comparison(tmp_path: Path) -> None:
    root = tmp_path / "fake"
    asyncio.run(Comparison(root).run())
    path = root / "judgements.jsonl"
    votes = []
    for line in (root / "key.jsonl").read_text().splitlines():
        key = json.loads(line)
        mix = key["origin"] in ("Chicago", "New York") and key["version"] == LIST.version
        votes.append(Verdict(id=key["id"], mix=mix, affordable_near=mix, manual_ok=True))

    def save() -> None:
        path.write_text("".join(v.model_dump_json() + "\n" for v in votes))

    save()
    assert all(score(root).values())
    for vote in votes[:12]:
        vote.mix = vote.affordable_near = True
    save()
    assert not score(root)["combined gain"]
    journal = root / "attempts.jsonl"
    original = journal.read_text()
    journal.write_text(original.replace('"accepted"', '"refused"', 1))
    with pytest.raises(ValueError, match="Missing accepted"):
        score(root)
    journal.write_text(original)
    blind = root / "blind.jsonl"
    rows = blind.read_text().splitlines()
    first = json.loads(rows[0])
    first["options"].pop()
    blind.write_text("\n".join([json.dumps(first), *rows[1:]]))
    with pytest.raises(ValueError, match="Blind row mismatch"):
        score(root)
    blind.write_text("\n".join(rows))
    votes.pop()
    save()
    with pytest.raises(ValueError, match="36 matching"):
        score(root)
    path.write_text('{"id":"bad","mix":"true"}')
    with pytest.raises(ValueError):
        score(root)
