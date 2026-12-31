"""T0043 paired comparison. Only --live can contact the provider."""

import argparse
import asyncio
import json
import os
import sys
from dataclasses import replace
from datetime import date, timedelta
from pathlib import Path
from secrets import SystemRandom
from time import perf_counter
from uuid import uuid4

from openai import AsyncOpenAI

from khondi_api.estimates.anywhere import AnywhereList
from khondi_api.estimates.anywhere_provider import (
    INPUT_CEILING,
    LIST,
    MIX,
    Prompt,
    fixture_list,
)
from khondi_api.estimates.anywhere_routes import check_list, cost
from khondi_api.estimates.openai import make_openai_client, prepare_openai_responses
from khondi_api.estimates.schemas import EstimateInput, ProviderFailure

CURRENT = replace(
    LIST, version="anywhere-list-v3", instructions=LIST.instructions.replace(MIX + " ", "")
)
MAXIMUM = cost(INPUT_CEILING, LIST.output_ceiling)
CAP = 110_000 - 6 * 2 * MAXIMUM
START = date(2027, 10, 3)
TRIPS = [
    EstimateInput(
        origin=city,
        adults=adults,
        children=children,
        budget_usd=budget,
        start_date=START,
        end_date=START + timedelta(days=nights),
    )
    for city, adults, children, nights, budget in (
        ("Chicago", 2, 0, 4, 4500),
        ("New York", 2, 0, 10, 10000),
        ("Anchorage", 2, 0, 6, 4500),
        ("Houston", 1, 0, 3, 800),
        ("Miami", 2, 0, 2, 400),
        ("Detroit", 4, 4, 1, 100),
    )
]


def append(path: Path, **fields: object) -> None:
    with path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(fields) + "\n")
        stream.flush()
        os.fsync(stream.fileno())


class Comparison:
    def __init__(self, directory: Path, client: AsyncOpenAI | None = None) -> None:
        # Exclusive across worktrees for the same operator, even after interruption.
        if directory.resolve() == (paid_directory().parent / "live").resolve():
            raise ValueError("First comparison is protected")
        directory.mkdir(parents=True, mode=0o700)
        self.directory = directory
        self.client = client
        self.reserved = 0

    async def search(
        self, prompt: Prompt[AnywhereList], trip: EstimateInput, label: str
    ) -> dict[str, object]:
        loop = asyncio.get_running_loop()
        start = loop.time()
        deadline = start + prompt.seconds
        content = prompt.input(trip)
        journal = self.directory / "attempts.jsonl"
        row: dict[str, object] = {"id": label, "trip": trip.model_dump(mode="json")}
        for number in (1, 2):
            cutoff = deadline - (prompt.retry_minimum if number == 2 else 0)
            if loop.time() > cutoff:
                break
            if self.reserved + MAXIMUM > CAP:
                raise RuntimeError("Comparison cap reached")
            self.reserved += MAXIMUM
            append(journal, id=label, attempt=number, reserved_microdollars=self.reserved)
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
                        await fixture_list(trip)
                        if self.client is None
                        else await replace(prompt, parse=capture).complete(
                            self.client, content, started
                        )
                    )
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
                        check_list(listing, trip, None)
                        report = listing.report(uuid4(), trip.budget_usd * 100)
                    except ValueError:
                        outcome = "list_refused"
                        retry = True
                    else:
                        outcome = "accepted"
                        row["options"] = [
                            listing.options[c.option_index].model_dump() | c.model_dump()
                            for c in report.options
                        ]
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
        return row

    async def run(self) -> None:
        (self.directory / "started").touch(exist_ok=False)
        rows = []
        for index, trip in enumerate(t for t in TRIPS for _ in range(3)):
            pair = (CURRENT, LIST) if index % 2 == 0 else (LIST, CURRENT)
            for prompt in pair:
                label = uuid4().hex
                append(
                    self.directory / "key.jsonl",
                    id=label,
                    version=prompt.version,
                    origin=trip.origin,
                )
                rows.append(await self.search(prompt, trip, label))
        SystemRandom().shuffle(rows)
        for row in rows:
            append(self.directory / "blind.jsonl", **row)


def paid_directory() -> Path:
    return Path.home() / ".khondi" / "T0043" / "live-v2"


async def main(live: bool) -> None:
    root = Path.home() / ".khondi" / "T0043"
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


if __name__ == "__main__":
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--live", action="store_true")
    asyncio.run(main(parser.parse_args().live))
