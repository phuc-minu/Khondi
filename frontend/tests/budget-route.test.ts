import { afterEach, describe, expect, it, vi } from "vitest";
import { POST } from "../src/app/api/budget/route";
import estimate from "../e2e/fixtures/budget-estimate.json";
import estimates from "../e2e/fixtures/budget-options.json";

const { auth } = vi.hoisted(() => ({ auth: vi.fn() }));
vi.mock("@clerk/nextjs/server", () => ({ auth }));

const start = new Date();
start.setUTCDate(start.getUTCDate() + 2);
const end = new Date(start);
end.setUTCDate(end.getUTCDate() + 3);
const trip = {
  origin: " SFO ", destination: " Costa Rica ", start_date: start.toISOString().slice(0, 10),
  end_date: end.toISOString().slice(0, 10), adults: 2, children: 0, budget_usd: 3000,
};

function request(body: string) {
  return new Request("http://localhost/api/budget", {
    method: "POST", headers: { "content-type": "application/json" }, body,
  });
}

describe("POST /api/budget", () => {
  afterEach(() => {
    vi.unstubAllEnvs();
    vi.unstubAllGlobals();
    vi.resetAllMocks();
  });

  function upstream(userId: string | null) {
    vi.stubEnv("ENVIRONMENT", "ci");
    vi.stubEnv("API_BASE_URL", "http://api.example/");
    const getToken = vi.fn(async () => "test-session-token");
    auth.mockResolvedValue({ userId, getToken });
    const fetch = vi.fn<typeof globalThis.fetch>();
    vi.stubGlobal("fetch", fetch);
    return { fetch, getToken };
  }

  it("rejects a signed-out request before reading its body or contacting the API", async () => {
    const { fetch, getToken } = upstream(null);
    const response = await POST(request("broken"));
    expect(response.status).toBe(401);
    expect(await response.json()).toEqual({ code: "unauthenticated", message: "Sign in to get an estimate." });
    expect(getToken).not.toHaveBeenCalled();
    expect(fetch).not.toHaveBeenCalled();
  });

  it("forwards a validated trip with the current session token", async () => {
    const { fetch } = upstream("test-account");
    const report = { ...estimate, options: [{ ...estimate.options[0], destination: "Costa Rica" }] };
    fetch.mockResolvedValue(Response.json(report));
    const response = await POST(request(JSON.stringify(trip)));
    expect(response.status).toBe(200);
    expect(await response.json()).toEqual(report);
    expect(fetch).toHaveBeenCalledWith("http://api.example/v1/budget-estimates", expect.objectContaining({
      redirect: "error",
      headers: { Authorization: "Bearer test-session-token", "content-type": "application/json" },
      body: JSON.stringify({ ...trip, origin: "SFO", destination: "Costa Rica" }),
    }));
  });

  it.each([undefined, "", "Anywhere"])("forwards %s as an open-ended destination", async (destination) => {
    const { fetch } = upstream("test-account");
    fetch.mockResolvedValue(Response.json(estimates));
    const response = await POST(request(JSON.stringify({ ...trip, destination })));
    expect(response.status).toBe(200);
    expect(await response.json()).toEqual(estimates);
    expect(fetch).toHaveBeenCalledOnce();
    expect(fetch).toHaveBeenCalledWith("http://api.example/v1/budget-estimates", expect.objectContaining({
      body: JSON.stringify({ ...trip, origin: "SFO", destination: null }),
    }));
  });

  it("returns field errors without echoing invalid values or forwarding them", async () => {
    const { fetch } = upstream("test-account");
    const response = await POST(request(JSON.stringify({ ...trip, origin: "x", destination: "x", budget_usd: 100.5 })));
    expect(response.status).toBe(422);
    expect(await response.json()).toEqual({
      code: "invalid_input",
      fields: [
        { field: "origin", message: expect.any(String) },
        { field: "destination", message: expect.any(String) },
        { field: "budget_usd", message: expect.any(String) },
      ],
    });
    expect(fetch).not.toHaveBeenCalled();
  });

  it.each(["network", "timeout", "non-JSON", "unknown shape", "wrong status"])("maps %s to unavailable", async (failure) => {
    const { fetch } = upstream("test-account");
    if (failure === "network" || failure === "timeout") {
      fetch.mockRejectedValue(failure === "network" ? new TypeError() : new DOMException("", "TimeoutError"));
    } else if (failure === "non-JSON") {
      fetch.mockResolvedValue(new Response("not JSON"));
    } else {
      fetch.mockResolvedValue(Response.json({ code: "limit_reached", reason: "in_flight", message: "Busy." }, {
        status: failure === "wrong status" ? 503 : 200,
      }));
    }
    const response = await POST(request(JSON.stringify(trip)));
    expect(response.status).toBe(503);
    expect(await response.json()).toMatchObject({ code: "provider_unavailable", reason: "unavailable" });
  });
});
