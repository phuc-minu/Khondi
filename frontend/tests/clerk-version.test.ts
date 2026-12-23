import { expect, test } from "vitest";
import { dependencies } from "../package.json";

test("pins Clerk Next.js to Core 3 or newer", () => {
  const version = dependencies["@clerk/nextjs"];
  expect(version).toMatch(/^\d+\.\d+\.\d+$/);
  expect(Number(version.split(".")[0])).toBeGreaterThanOrEqual(7);
});
