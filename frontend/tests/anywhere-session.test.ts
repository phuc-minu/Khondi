import { expect, it } from "vitest";
import { resolveReportSession } from "../src/lib/anywhere-session";

it.each([
  { owner: undefined, observed: undefined, expected: undefined },
  { owner: undefined, observed: "session-a", expected: "session-a" },
  { owner: undefined, observed: null, expected: null },
  { owner: "session-a", observed: undefined, expected: "session-a" },
  { owner: "session-a", observed: "session-a", expected: "session-a" },
  { owner: "session-a", observed: "session-b", expected: null },
  { owner: "session-a", observed: null, expected: null },
])("resolves owner $owner when Clerk reports $observed", ({ owner, observed, expected }) => {
  expect(resolveReportSession(owner, observed)).toBe(expected);
});

it("keeps the adopted session through a transient unknown state and clears it on a switch", () => {
  const adopted = resolveReportSession(undefined, "session-a");
  expect(adopted).toBe("session-a");
  if (adopted === null) throw new Error("Expected the first known session to be adopted");
  const reloading = resolveReportSession(adopted, undefined);
  expect(reloading).toBe("session-a");
  if (reloading === null) throw new Error("Expected the session to survive an unknown snapshot");
  expect(resolveReportSession(reloading, "session-a")).toBe("session-a");
  expect(resolveReportSession(reloading, "session-b")).toBeNull();
});
