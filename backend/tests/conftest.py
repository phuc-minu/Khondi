import asyncio
import io
import json
import logging
import os
import uuid
from collections.abc import Callable, Iterator
from urllib.parse import urlsplit, urlunsplit

import asyncpg
import pytest
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

from khondi_api import telemetry

LogLines = Callable[[], list[dict[str, object]]]


async def admin(url: str, statement: str) -> None:
    connection = await asyncpg.connect(url)
    try:
        await connection.execute(statement)
    finally:
        await connection.close()


async def fetch_value(url: str, query: str) -> object:
    connection = await asyncpg.connect(url)
    try:
        return await connection.fetchval(query)
    finally:
        await connection.close()


@pytest.fixture
def fresh_database() -> Iterator[str]:
    # The CI backend job's DATABASE_URL points at a superuser on its PostgreSQL service.
    base = os.environ["DATABASE_URL"]
    name = f"khondi_test_{uuid.uuid4().hex[:12]}"
    parts = urlsplit(base)
    asyncio.run(admin(base, f'CREATE DATABASE "{name}"'))
    try:
        yield urlunsplit((parts.scheme, parts.netloc, f"/{name}", "", ""))
    finally:
        asyncio.run(admin(base, f'DROP DATABASE "{name}" WITH (FORCE)'))


@pytest.fixture(scope="session")
def span_exporter() -> InMemorySpanExporter:
    # The global tracer provider can be set once per process; whichever setup_telemetry call
    # comes first installs it, and this exporter sees the same redacted spans OTLP would.
    telemetry.setup_telemetry("khondi-api", "ci", None)
    provider = trace.get_tracer_provider()
    assert isinstance(provider, TracerProvider)
    exporter = InMemorySpanExporter()
    provider.add_span_processor(SimpleSpanProcessor(telemetry.RedactingSpanExporter(exporter)))
    return exporter


@pytest.fixture
def spans(span_exporter: InMemorySpanExporter) -> InMemorySpanExporter:
    span_exporter.clear()
    return span_exporter


@pytest.fixture
def log_lines(spans: InMemorySpanExporter) -> Iterator[LogLines]:
    stream = io.StringIO()
    handler = telemetry.json_handler(stream, "khondi-api", "ci")
    logging.getLogger().addHandler(handler)
    yield lambda: [json.loads(line) for line in stream.getvalue().splitlines()]
    logging.getLogger().removeHandler(handler)
