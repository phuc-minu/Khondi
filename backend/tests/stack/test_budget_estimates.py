import os
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from uuid import uuid4
from zoneinfo import ZoneInfo

import httpx
import jwt
import pytest
from pydantic import BaseModel
from test_budget_contract import assert_budget_error_contract

from khondi_api.estimates.service import BudgetEstimate

from .conftest import Compose, Database, StackSettings

pytestmark = [pytest.mark.stack, pytest.mark.fixture_stack]


class EstimateLog(BaseModel):
    trace_id: str
    message: str
    model: str | None = None
    outcome: str | None = None


@pytest.mark.parametrize("destination", ["Lisbon", ""])
def test_authenticated_fixture_accounts_for_spend_and_rejects_denied_requests(
    stack: StackSettings, compose: Compose, database: Database, destination: str
) -> None:
    assert compose.text("exec", "-T", "api", "printenv", "ESTIMATE_PROVIDER") == "fixture"
    signing_key = Path(os.environ["STACK_CLERK_SIGNING_KEY_FILE"]).read_bytes()
    subject = f"t0026-{uuid4().hex}"
    origin = f"T0026 Synthetic Origin {uuid4().hex}"
    start = datetime.now(ZoneInfo("America/Chicago")).date() + timedelta(days=2)
    dates = (start.isoformat(), (start + timedelta(days=3)).isoformat())
    trip = {
        "origin": origin,
        "destination": destination,
        "start_date": dates[0],
        "end_date": dates[1],
        "adults": 2,
        "children": 0,
        "budget_usd": 3000,
    }
    now = datetime.now(UTC)
    claims = {
        "sub": subject,
        "sid": "t0026-session",
        "azp": "http://localhost:3000",
        "nbf": now - timedelta(minutes=2),
        "exp": now + timedelta(minutes=5),
    }
    valid = jwt.encode(claims, signing_key, algorithm="RS256")
    wrong_party = jwt.encode(
        claims | {"azp": "https://wrong.example"}, signing_key, algorithm="RS256"
    )
    expired = jwt.encode(
        claims | {"exp": now - timedelta(minutes=1)}, signing_key, algorithm="RS256"
    )
    trace_outcomes: dict[str, str] = {}
    provider_trace = ""

    spent_sql = "SELECT coalesce(sum(spent_microdollars), 0) FROM estimate_spend"
    spent_before = database.fetchval(spent_sql)
    with httpx.Client(base_url=stack.api("/"), timeout=10) as client:
        for token, status, outcome in (
            (None, 401, "unauthenticated"),
            (wrong_party, 401, "unauthenticated"),
            (expired, 401, "unauthenticated"),
            (valid, 200, "ok"),
            (valid, 429, "limit_reached"),
        ):
            trace_id = uuid4().hex
            headers = {"traceparent": f"00-{trace_id}-0123456789abcdef-01"}
            if token is not None:
                headers["Authorization"] = f"Bearer {token}"
            response = client.post("/v1/budget-estimates", json=trip, headers=headers)
            assert response.status_code == status
            trace_outcomes[trace_id] = outcome
            if status == 200:
                estimate = BudgetEstimate.model_validate_json(response.content)
                first = estimate.options[0]
                if destination:
                    assert first.total_cents == 300_000 and first.status == "on"
                    assert [option.destination for option in estimate.options] == [destination]
                else:
                    assert [option.total_cents for option in estimate.options] == [
                        280_000,
                        290_000,
                        300_000,
                        305_000,
                        320_000,
                    ]
                    assert len({option.destination for option in estimate.options}) == 5
                provider_trace = trace_id
            else:
                assert_budget_error_contract(response)
                assert response.json()["code"] == outcome
                if status == 429:
                    assert response.json()["reason"] == "daily"

    assert database.fetchval("SELECT count FROM estimate_usage WHERE subject = $1", subject) == 1
    # Synthetic rates of 1 and 2 microdollars per token for the fixture's 250 input and 350 output.
    assert isinstance(spent_before, Decimal)
    assert database.fetchval(spent_sql) == spent_before + 950
    assert database.fetchval("SELECT count(*) FROM estimate_reservation") == 0
    assert database.fetchval("SELECT sum(reserved_microdollars) FROM estimate_spend") == 0

    logs = compose.text("logs", "--no-color", "--no-log-prefix", "api")
    for submitted_text in (origin, *dates):
        assert submitted_text not in logs, "Synthetic trip text reached the API logs."
    entries = [
        EstimateLog.model_validate_json(line) for line in logs.splitlines() if line.startswith("{")
    ]
    recorded = [entry for entry in entries if entry.trace_id in trace_outcomes]
    assert {
        entry.trace_id: entry.outcome for entry in recorded if entry.message == "estimate.request"
    } == trace_outcomes
    assert [
        (entry.trace_id, entry.model) for entry in recorded if entry.message == "estimate.provider"
    ] == [(provider_trace, "fixture")]
