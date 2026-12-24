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

  it("rejects duplicate categories, invalid breakdowns, missing bases and fractional cents", () => {
    const [first, ...remaining] = estimate.lines;
    const [item] = first.breakdown;
    const freeItems = Array.from({ length: 6 }, () => ({ label: "Free item", amount_cents: 0 }));
    for (const lines of [
      [...remaining, remaining[0]], [...remaining, { ...first, basis: "" }],
      [...remaining, { ...first, amount_cents: 9.5 }],
      [...remaining, { ...first, explanation: "x".repeat(401) }],
      [...remaining, { ...first, breakdown: [] }],
      [...remaining, { ...first, breakdown: [{ ...item, amount_cents: item.amount_cents - 1 }] }],
      [...remaining, { ...first, breakdown: [{ ...item, label: "x".repeat(81) }] }],
      [...remaining, { ...first, breakdown: [item, ...freeItems] }],
    ]) expect(budgetEstimate.safeParse({ ...estimate, lines }).success).toBe(false);
  });

  it("uses the Chicago calendar, including across changes in daylight saving time", () => {
    const schema = estimateRequest(new Date("2026-03-08T02:00:00Z"));
    const trip = {
      origin: " Chicago ", destination: " 日本 ", adults: 8, children: 6, budget_usd: 100000,
      start_date: "2026-03-07", end_date: "2026-03-21",
    };
    expect(schema.parse(trip)).toMatchObject({ origin: "Chicago", destination: "日本" });
    expect(schema.parse({ ...trip, destination: "🌍".repeat(80) }).destination).toBe("🌍".repeat(80));
    for (const changes of [
      { start_date: "2026-03-06" }, { end_date: "2026-03-22" }, { end_date: "2026-03-07" },
      { start_date: "2027-03-08", end_date: "2027-03-09" }, { adults: "8" }, { children: 7 },
      { budget_usd: 99 }, { budget_usd: 3000.5 }, { end_date: "2026-03-00" },
      { destination: " x " }, { destination: "🌍".repeat(81) }, { unexpected: "value" },
    ]) expect(schema.safeParse({ ...trip, ...changes }).success).toBe(false);
    expect(schema.safeParse({ ...trip, start_date: "2027-03-07", end_date: "2027-03-08" }).success).toBe(true);
  });
});
