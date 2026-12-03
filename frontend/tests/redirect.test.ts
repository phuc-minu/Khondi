import { describe, expect, it } from "vitest";
import { safeRedirect } from "../src/lib/redirect";

describe("safeRedirect", () => {
  it("accepts the exact Home path", () => {
    expect(safeRedirect("/home")).toBe("/home");
  });

  it("accepts the exact Budget path", () => {
    expect(safeRedirect("/budget")).toBe("/budget");
  });

  it.each([
    null, "", "https://evil.example", "//evil.example", "/\\evil.example",
    "/%2Fhome", "/%2e/home", "/./home", " /home", "/home ", "/home\n",
    "/about", "/home/", "/home?next=/about", "/%62udget", "/budget/", "/budget?origin=SFO",
  ])("falls back to Home for %j", (value) => {
    expect(safeRedirect(value)).toBe("/home");
  });
});
