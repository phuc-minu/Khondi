import asyncio
import json
from dataclasses import replace
from hashlib import sha256
from pathlib import Path

import httpx
import pytest
from openai import AsyncOpenAI
from test_openai_estimates import synthetic_response

from evals.near_and_far import CAP, CURRENT, MAXIMUM, TRIPS, Comparison, main
from khondi_api.estimates.anywhere_provider import COUNTRY_LIST, LIST, MIX
from khondi_api.estimates.openai import prepare_openai_responses


def test_prompt_bytes_and_ceiling() -> None:
    assert sha256(CURRENT.instructions.encode()).hexdigest() == (
        "88b599902513ed35aa66303cfccc1e80ccb821624136217f9194e7334f0f7aa2"
    )
    assert sha256(COUNTRY_LIST.instructions.encode()).hexdigest() == (
        "06ab0409298b9639afab28430112ef6f55c91e35a50c4cc2716a3e7fd11a6b47"
    )
    assert MIX in LIST.instructions and MIX == (
        "Only consider journeys that leave useful time at the destination. Include a "
        "farther place only if the whole party's full trip fits the budget. If nearby and "
        "farther trips both fit, include at least one of each within budget. Fill all "
        "remaining slots with the cheapest feasible choices. Never add flights for variety."
    )
    trip = TRIPS[0].model_copy(update={"origin": chr(1) * 80, "budget_usd": 100000})
    encoded = json.dumps(
        [LIST.input(trip), LIST.schema, LIST.instructions],
        ensure_ascii=False,
        separators=(",", ":"),
    ).encode()
    assert len(encoded) + 1024 == 3607
    assert TRIPS[0].budget_usd == 4500
    assert MAXIMUM == 1210 and 72 * MAXIMUM <= CAP == 95480


def records(directory: Path, name: str) -> list[dict[str, object]]:
    return [json.loads(line) for line in (directory / f"{name}.jsonl").read_text().splitlines()]


def test_fake_blind_pairs(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    asyncio.run(main(False))
    (directory,) = (tmp_path / ".khondi" / "T0043").glob("fake-*")
    key = records(directory, "key")
    blind = records(directory, "blind")
    assert [r["version"] for r in key] == [
        CURRENT.version,
        LIST.version,
        LIST.version,
        CURRENT.version,
    ] * 9
    assert [r["origin"] for r in key] == [t.origin for t in TRIPS for _ in range(6)]
    assert len(blind) == 36
    assert {r["id"] for r in blind} == {r["id"] for r in key}
    assert "anywhere-list" not in json.dumps(blind)
    assert all(set(r) == {"id", "trip", "options"} for r in blind)
    with pytest.raises(FileExistsError):
        Comparison(directory)


def test_attempt_journal_and_cap(tmp_path: Path) -> None:
    directory = tmp_path / "live"
    answers = iter([synthetic_response("bad"), synthetic_response("", "refused")])

    def handle(request: httpx.Request) -> httpx.Response:
        assert json.loads(request.content)["instructions"] == LIST.instructions
        assert records(directory, "attempts")[-1]["reserved_microdollars"] == run.reserved
        return httpx.Response(200, json=next(answers))

    async def exercise() -> None:
        async with AsyncOpenAI(
            api_key="synthetic",
            max_retries=0,
            http_client=httpx.AsyncClient(transport=httpx.MockTransport(handle)),
        ) as client:
            prepare_openai_responses(client)
            run.client = client
            run.reserved = CAP - 2 * MAXIMUM
            await run.search(LIST, TRIPS[0], "first")
            with pytest.raises(RuntimeError, match="cap"):
                await run.search(CURRENT, TRIPS[0], "blocked")

    run = Comparison(directory)
    asyncio.run(exercise())
    events = records(directory, "attempts")
    assert len(events) == 4
    assert events[1]["answer"] == "bad" and events[1]["outcome"] == "invalid_output"
    assert events[3]["outcome"] == "refused" and events[3]["attempt"] == 2
    assert events[3]["cost_microdollars"] == 200 and "seconds" in events[3]


@pytest.mark.parametrize("interrupt", [False, True])
def test_timeout_or_interruption(tmp_path: Path, interrupt: bool) -> None:
    directory = tmp_path / "live"

    async def handle(request: httpx.Request) -> httpx.Response:
        if interrupt:
            raise asyncio.CancelledError
        await asyncio.sleep(2)
        pytest.fail("Exceeded the shortened test deadline")

    async def exercise() -> None:
        async with AsyncOpenAI(
            api_key="synthetic",
            max_retries=0,
            http_client=httpx.AsyncClient(transport=httpx.MockTransport(handle)),
        ) as client:
            prepare_openai_responses(client)
            run = Comparison(directory, client)
            await run.search(replace(LIST, seconds=0.2), TRIPS[0], "first")

    if interrupt:
        with pytest.raises(asyncio.CancelledError):
            asyncio.run(exercise())
    else:
        asyncio.run(exercise())
    events = records(directory, "attempts")
    assert events[0]["reserved_microdollars"] == MAXIMUM
    if interrupt:
        assert len(events) == 1
    else:
        assert len(events) == 2 and events[1]["outcome"] == "timeout"
        assert events[1]["cost_microdollars"] == MAXIMUM
    with pytest.raises(FileExistsError):
        Comparison(directory)
