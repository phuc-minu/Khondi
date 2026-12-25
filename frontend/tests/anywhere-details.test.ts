import { expect, it } from "vitest";
import { updateDetails } from "../src/lib/anywhere-details";
import { budgetOption } from "../src/lib/budget-estimate";
import fixture from "../e2e/fixtures/budget-options.json";

const estimate = budgetOption.parse(fixture.options[0]);
const loaded = { type: "settle", index: 3, result: { kind: "loaded", estimate } } as const;

it("leaves the current selection alone when another request finishes", () => {
  let state = updateDetails({ results: {} }, { type: "start", index: 3 });
  state = updateDetails(state, { type: "start", index: 1 });
  state = updateDetails(state, loaded);
  expect(state.selected).toBe(1);
  expect(state.results[1]).toEqual({ kind: "pending" });
  expect(state.results[3]).toEqual(loaded.result);
});

it("keeps a successful detail available after Back and cannot settle it twice", () => {
  let state = updateDetails({ results: {} }, { type: "start", index: 3 });
  state = updateDetails(state, { type: "back" });
  state = updateDetails(state, loaded);
  expect(state.selected).toBeUndefined();
  expect(updateDetails(state, loaded)).toBe(state);
  expect(updateDetails(state, { type: "select", index: 3 }).results[3]).toEqual(loaded.result);
});

it("starts each report with no cached detail and ignores a settlement without a request", () => {
  const initial = { results: {} };
  expect(updateDetails(initial, loaded)).toBe(initial);
});
