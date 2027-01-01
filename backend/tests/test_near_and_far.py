import asyncio
import json
from dataclasses import replace
from hashlib import sha256
from pathlib import Path

import httpx
import pytest
from openai import AsyncOpenAI
from test_openai_estimates import synthetic_response

from evals.near_and_far import CAP, COUNTRY, CURRENT, MAXIMUM, PAIRS, TRIPS, Comparison
from khondi_api.estimates.anywhere_provider import COUNTRY_LIST, DETAIL, LIST
from khondi_api.estimates.openai import prepare_openai_responses
from khondi_api.estimates.prompt import (
    SYSTEM_PROMPT,
    fixed_input_token_bound,
    output_schema,
    user_message,
)


def test_lodging_and_input_capacity() -> None:
    for text in (SYSTEM_PROMPT, LIST.instructions, COUNTRY_LIST.instructions):
        for phrase in (
            "each place on those dates",
            "typical mid-range",
            "enough private rooms or units",
            "everyone including children, every night",
            "shared rooms once, not per person",
            "taxes and required fees once in Lodging, never Other",
        ):
            assert phrase in text
    fixed = fixed_input_token_bound(output_schema())
    assert fixed <= 4106
    longest = TRIPS["ny"].model_copy(
        update={"origin": "a" * 80, "destination": "b" * 80, "budget_usd": 100000}
    )
    assert fixed + len(user_message(longest).encode()) <= 4600
    escaped = longest.model_copy(update={"origin": chr(1) * 80, "destination": chr(2) * 80})
    for prompt in (LIST, COUNTRY_LIST):
        assert prompt.input(escaped)


def test_prompt_bytes_and_ceiling() -> None:
    assert sha256(CURRENT.instructions.encode()).hexdigest() == (
        "88b599902513ed35aa66303cfccc1e80ccb821624136217f9194e7334f0f7aa2"
    )
    assert sha256(COUNTRY.instructions.encode()).hexdigest() == (
        "06ab0409298b9639afab28430112ef6f55c91e35a50c4cc2716a3e7fd11a6b47"
    )
    assert sha256(DETAIL.instructions.encode()).hexdigest() == (
        "429bf184766e91cf3c6bec3d700c45307f98ad6c4acc9fedab71288dd87213c0"
    )
    assert MAXIMUM == 1210 and 56 * MAXIMUM <= CAP == 68000


def records(directory: Path, name: str) -> list[dict[str, object]]:
    return [json.loads(line) for line in (directory / f"{name}.jsonl").read_text().splitlines()]


def test_fake_pairs(tmp_path: Path) -> None:
    directory = tmp_path / "fake"
    run = Comparison(directory)
    asyncio.run(run.run())
    rows = records(directory, "results")
    assert len(rows) == len(PAIRS) == 28
    assert [r["version"] for r in rows] == [
        CURRENT.version,
        LIST.version,
        LIST.version,
        CURRENT.version,
    ] * 4 + [COUNTRY.version, COUNTRY_LIST.version, COUNTRY_LIST.version, COUNTRY.version] * 2 + [
        CURRENT.version,
        LIST.version,
        LIST.version,
        CURRENT.version,
    ]
    assert [r["trip"] for r in rows] == ["ny"] * 8 + ["miami"] * 8 + ["morocco"] * 8 + [
        "detroit"
    ] * 4
    assert json.loads((directory / "shared.json").read_text())
    with pytest.raises(FileExistsError):
        asyncio.run(run.run())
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
            await run.search(LIST, "ny", "first")
            with pytest.raises(RuntimeError, match="cap"):
                await run.search(CURRENT, "ny", "blocked")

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
            await run.search(replace(LIST, seconds=0.2), "ny", "first")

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
