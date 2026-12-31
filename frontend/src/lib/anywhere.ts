import { z } from "zod";
import { budgetMatch, budgetOption, cents, costLabel, destinationKey, incomplete, place, timestamp, upstreamError } from "./budget-estimate";
import { formatUsdCents } from "./money";

export const reportTokenLimit = 16 * 1024;
const reportToken = z.string().max(reportTokenLimit);
const optionIndex = z.number().int().min(0).max(4);
export const detailSelection = z.strictObject({ report_token: reportToken, option_index: optionIndex });
const card = budgetMatch.extend({
  option_index: optionIndex,
  destination: place("Expected a destination."),
  reason: z.string().trim().refine((value) => value.length > 0 && [...value].length <= 200),
  label: costLabel,
});

const anywhereReport = z.strictObject({
  version: z.literal("anywhere-v1"),
  report_id: z.uuid(),
  report_token: reportToken.regex(/^[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+$/u),
  expires_at: timestamp,
  currency: z.literal("USD"),
  budget_cents: cents,
  options: z.array(card).length(5),
}).refine(({ options, budget_cents }) => {
  const uniqueNames = new Set(options.map(({ destination }) => destinationKey(destination))).size;
  const uniqueIndices = new Set(options.map(({ option_index }) => option_index)).size;
  return uniqueNames === 5 && uniqueIndices === 5 && options.every((entry) => {
    return entry.difference_cents === budget_cents - entry.total_cents &&
      entry.status === (entry.difference_cents > 0 ? "under" : entry.difference_cents < 0 ? "over" : "on");
  });
});

const detailErrors = z.strictObject({
  code: z.enum(["report_invalid", "detail_exhausted", "detail_in_progress"]),
  message: z.string().min(1),
});

export type AnywhereReport = z.infer<typeof anywhereReport>;
export type AnywhereCard = z.infer<typeof card>;
export type DetailError = z.infer<typeof detailErrors>;

export function allOverBudgetMessage({ options, budget_cents }: AnywhereReport): string | undefined {
  if (options.every(({ status }) => status === "over")) {
    return `None of these estimates fit your ${formatUsdCents(budget_cents)} budget.`;
  }
}

export function isMoneyReason(reason: string): boolean {
  return /\$|\b(?:budget|prices?|priced|costs?|cheap|cheaper|cheapest|affordable|inexpensive|expensive|usd)\b/i.test(reason);
}

export function anywhereReportAnswer(status: number, payload: unknown) {
  if (status !== 200) return upstreamError(status, payload);
  const report = anywhereReport.safeParse(payload).data;
  if (!report) return undefined;
  const ordered = report.options.every((entry, index) => {
    const previous = report.options[index - 1];
    // Both groups share one validated budget, so sorting by total also puts affordable entries first.
    return !previous || previous.total_cents < entry.total_cents ||
      (previous.total_cents === entry.total_cents && previous.option_index < entry.option_index);
  });
  return ordered ? report : incomplete;
}

export function anywhereDetailAnswer(status: number, payload: unknown) {
  if (status === 200) {
    const option = budgetOption.safeParse(payload).data;
    if (option && option.lines.reduce((sum, line) => sum + line.amount_cents, 0) === option.total_cents) return option;
  }
  const error = detailErrors.safeParse(payload).data;
  if (error && status === (error.code === "report_invalid" ? 410 : 409)) return error;
  return upstreamError(status, payload);
}
