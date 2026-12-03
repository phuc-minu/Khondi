import { describe, expect, it } from "vitest";
import estimate from "../e2e/fixtures/budget-estimate.json";
import errors from "../e2e/fixtures/budget-errors.json";
import { budgetEstimate, estimateRequest, upstreamAnswer } from "../src/lib/budget-estimate";

describe("budget API contract", () => {
  it("accepts the fixture provider response and its typed errors", () => {
    expect(upstreamAnswer(200, estimate)).toEqual(estimate);
    for (const { body, status } of errors) {
      expect(upstreamAnswer(status, body)).toEqual(body);
    }
  });

  it("rejects duplicate categories, missing bases and fractional cents", () => {
    const [first, ...remaining] = estimate.lines;
    for (const lines of [
      [...remaining, remaining[0]], [...remaining, { ...first, basis: "" }],
      [...remaining, { ...first, amount_cents: 9.5 }],
    ]) expect(budgetEstimate.safeParse({ ...estimate, lines }).success).toBe(false);
  });

  it("uses the Chicago calendar, including across changes in daylight saving time", () => {
    const schema = estimateRequest(new Date("2026-03-08T02:00:00Z"));
    const trip = {
      origin: " Chicago ", destination: "new-orleans", adults: 8, children: 6, budget_usd: 100000,
      start_date: "2026-03-07", end_date: "2026-03-21",
    };
    expect(schema.parse(trip).origin).toBe("Chicago");
    for (const changes of [
      { start_date: "2026-03-06" }, { end_date: "2026-03-22" }, { end_date: "2026-03-07" },
      { start_date: "2027-03-08", end_date: "2027-03-09" }, { adults: "8" }, { children: 7 },
      { budget_usd: 99 }, { budget_usd: 3000.5 }, { end_date: "2026-03-00" },
      { destination: "chicago" }, { unexpected: "value" },
    ]) expect(schema.safeParse({ ...trip, ...changes }).success).toBe(false);
    expect(schema.safeParse({ ...trip, start_date: "2027-03-07", end_date: "2027-03-08" }).success).toBe(true);
  });
});
