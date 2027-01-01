"""T0046 paired comparison. Only --live can contact the provider."""

import argparse
import asyncio
import json
import os
import sys
from dataclasses import replace
from datetime import date, timedelta
from pathlib import Path
from time import perf_counter
from uuid import uuid4

from openai import APIError, AsyncOpenAI
from pydantic import BaseModel, Field

from khondi_api.estimates.anywhere import AnywhereList
from khondi_api.estimates.anywhere_provider import (
    COUNTRY_LIST,
    INPUT_CEILING,
    LIST,
    Prompt,
    fixture_list,
)
from khondi_api.estimates.anywhere_routes import check_list, cost
from khondi_api.estimates.openai import make_openai_client, prepare_openai_responses
from khondi_api.estimates.prompt import LODGING
from khondi_api.estimates.schemas import EstimateInput, ProviderFailure, destination_key


def baseline(prompt: Prompt[AnywhereList], version: str) -> Prompt[AnywhereList]:
    return replace(prompt, version=version, instructions=prompt.instructions.replace(LODGING, ""))


CURRENT = baseline(LIST, "anywhere-list-v3")
COUNTRY = baseline(COUNTRY_LIST, "country-list-v2")
MAXIMUM = cost(INPUT_CEILING, LIST.output_ceiling)
CAP = 68_000
START = date(2027, 10, 3)
TRIPS = {
    name: EstimateInput(
        origin=city,
        destination="Morocco" if name == "morocco" else None,
        adults=4 if name == "detroit" else 2,
        children=4 if name == "detroit" else 0,
        budget_usd=budget,
        start_date=START,
        end_date=START + timedelta(days=1 if name == "detroit" else 2),
    )
    for name, city, budget in (
        ("ny", "New York", 1200),
        ("miami", "Miami", 900),
        ("morocco", "Miami", 2400),
        ("detroit", "Detroit", 100),
    )
}
PAIRS = [
    (name, prompt)
    for name, trip in TRIPS.items()
    for index in range(2 if name == "detroit" else 4)
    for prompt in ((COUNTRY, COUNTRY_LIST) if trip.destination else (CURRENT, LIST))[
        :: 1 if index % 2 == 0 else -1
    ]
]


class Row(BaseModel):
    trip: str
    version: str
    seconds: float = Field(ge=0, allow_inf_nan=False)
    listing: AnywhereList | None

    @property
    def new(self) -> bool:
        return self.version in (LIST.version, COUNTRY_LIST.version)


def shared(rows: list[Row]) -> list[tuple[str, str]]:
    def places(new: bool) -> set[tuple[str, str]]:
        return {
            (r.trip, destination_key(o.destination))
            for r in rows
            if r.new == new and r.listing
            for o in r.listing.options
        }

    return sorted(places(True) & places(False))


def append(path: Path, **fields: object) -> None:
    with path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(fields) + "\n")
        stream.flush()
        os.fsync(stream.fileno())


class Comparison:
    def __init__(self, directory: Path, client: AsyncOpenAI | None = None) -> None:
        # Exclusive across worktrees for the same operator, even after interruption.
        if directory.resolve().is_relative_to(Path(__file__).resolve().parents[2]):
            raise ValueError("Choose output outside the repository")
        directory.mkdir(parents=True, mode=0o700)
        self.directory = directory
        self.client = client
        self.reserved = 0

    async def search(self, prompt: Prompt[AnywhereList], name: str, label: str) -> Row:
        trip = TRIPS[name]
        loop = asyncio.get_running_loop()
        start = loop.time()
        deadline = start + prompt.seconds
        content = prompt.input(trip)
        journal = self.directory / "attempts.jsonl"
        accepted: AnywhereList | None = None
        elapsed = 0.0
        for number in (1, 2):
            cutoff = deadline - (prompt.retry_minimum if number == 2 else 0)
            if loop.time() > cutoff:
                break
            if self.reserved + MAXIMUM > CAP:
                raise RuntimeError("Comparison cap reached")
            self.reserved += MAXIMUM
            append(
                journal,
                id=label,
                trip=name,
                version=prompt.version,
                attempt=number,
                reserved_microdollars=self.reserved,
            )
            if loop.time() > cutoff:
                append(journal, id=label, attempt=number, outcome="unstarted", cost_microdollars=0)
                break
            event: dict[str, object] = {}

            def capture(body: str) -> AnywhereList:
                event["answer"] = body
                return prompt.parse(body)

            started = perf_counter()
            charge = MAXIMUM if self.client else 0
            retry = False
            try:
                async with asyncio.timeout_at(deadline):
                    result = (
                        await fixture_list(trip.model_copy(update={"destination": None}))
                        if self.client is None
                        else await replace(prompt, parse=capture).complete(
                            self.client, content, started
                        )
                    )
            except APIError:
                outcome = "provider_error"
            except TimeoutError:
                outcome = "timeout"
            else:
                usage = result.usage if isinstance(result, ProviderFailure) else result[1]
                if usage:
                    event["usage"] = usage.model_dump()
                    if self.client:
                        charge = cost(usage.input_tokens, usage.output_tokens)
                if isinstance(result, ProviderFailure):
                    outcome = "refused" if result.refused else result.kind
                    retry = result.kind == "invalid_output" or result.retryable
                else:
                    listing = result[0]
                    event["listing"] = listing.model_dump()
                    try:
                        check_list(
                            listing,
                            trip,
                            destination_key(trip.destination) if trip.destination else None,
                        )
                        listing.report(uuid4(), trip.budget_usd * 100)
                    except ValueError:
                        outcome = "list_refused"
                        retry = True
                    else:
                        outcome = "accepted"
                        accepted = listing
            elapsed = loop.time() - start
            append(
                journal,
                id=label,
                attempt=number,
                outcome=outcome,
                seconds=elapsed,
                attempt_seconds=perf_counter() - started,
                cost_microdollars=charge,
                **event,
            )
            if charge > MAXIMUM:
                raise RuntimeError("Reported usage exceeds reservation")
            if not retry:
                break
        return Row(trip=name, version=prompt.version, seconds=elapsed, listing=accepted)

    async def run(self) -> None:
        (self.directory / "started").touch(exist_ok=False)
        rows = []
        for index, (name, prompt) in enumerate(PAIRS):
            row = await self.search(prompt, name, str(index))
            append(self.directory / "results.jsonl", id=index, **row.model_dump())
            rows.append(row)
        with (self.directory / "shared.json").open("x", encoding="utf8") as stream:
            json.dump([dict(trip=t, place=p) for t, p in shared(rows)], stream, indent=2)


def paid_directory() -> Path:
    return Path.home() / ".khondi" / "T0046" / "live"


async def main(live: bool) -> None:
    root = Path.home() / ".khondi" / "T0046"
    if not live:
        directory = root / f"fake-{uuid4().hex}"
        await Comparison(directory).run()
        sys.stdout.write(f"{directory}\n")
        return
    if not os.environ.get("OPENAI_API_KEY"):
        raise SystemExit("OPENAI_API_KEY required")
    async with make_openai_client() as client:
        prepare_openai_responses(client)
        await Comparison(paid_directory(), client).run()
        sys.stdout.write(f"{paid_directory()}\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--live", action="store_true")
    asyncio.run(main(parser.parse_args().live))
