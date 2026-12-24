import type { DetailError } from "./anywhere";
import type { BudgetError, BudgetOption } from "./budget-estimate";

export type DetailResult =
  | { kind: "pending" }
  | { kind: "loaded"; estimate: BudgetOption }
  | { kind: "failed"; error: BudgetError | DetailError };

type DetailState = { selected?: number; results: Partial<Record<number, DetailResult>> };
type DetailAction =
  | { type: "back" }
  | { type: "select" | "start"; index: number }
  | { type: "settle"; index: number; result: Exclude<DetailResult, { kind: "pending" }> };

export function updateDetails(state: DetailState, action: DetailAction): DetailState {
  if (action.type === "back") return { ...state, selected: undefined };
  if (action.type === "select") return { ...state, selected: action.index };
  if (action.type === "start") return {
    selected: action.index,
    results: { ...state.results, [action.index]: { kind: "pending" } },
  };
  if (action.type === "settle" && state.results[action.index]?.kind === "pending") {
    return { ...state, results: { ...state.results, [action.index]: action.result } };
  }
  return state;
}
