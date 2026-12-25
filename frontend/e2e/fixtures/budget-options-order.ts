import fixture from "./budget-options.json";

// Expected display order while the JSON array keeps the stub's original option indices.
export const affordableOrder = [3, 2, 0, 1, 4].map((index) => fixture.options[index]);
