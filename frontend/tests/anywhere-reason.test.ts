import { describe, expect, it } from "vitest";
import { isMoneyReason } from "../src/lib/anywhere";

describe("Anywhere card reasons", () => {
  it.each([
    "Fits your budget", "Low PRICE", "Low prices", "Fairly priced", "Low cost", "Lower costs",
    "Cheap eats", "Cheaper option", "Cheapest option", "Affordable stay", "Inexpensive hotels",
    "Expensive tickets", "Pay in usd", "$99",
  ])("hides %s", (reason) => {
    expect(isMoneyReason(reason)).toBe(true);
  });

  it.each([
    "Walkable neighborhoods and live music.", "Costa Rica", "Costumes and a budgetary history",
  ])("keeps %s", (reason) => {
    expect(isMoneyReason(reason)).toBe(false);
  });
});
