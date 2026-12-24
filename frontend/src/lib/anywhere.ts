import { z } from "zod";
import { budgetMatch, budgetOption, cents, costLabel, destinationKey, place, timestamp, upstreamError } from "./budget-estimate";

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
  return uniqueNames === 5 && uniqueIndices === 5 && options.every((entry, index) => {
    const previous = options[index - 1];
    const distance = Math.abs(entry.difference_cents);
    const previousDistance = previous && Math.abs(previous.difference_cents);
    return entry.difference_cents === budget_cents - entry.total_cents &&
      entry.status === (entry.difference_cents > 0 ? "under" : entry.difference_cents < 0 ? "over" : "on") &&
      (!previous || previousDistance < distance || (previousDistance === distance && previous.total_cents <= entry.total_cents));
  });
});

const detailErrors = z.strictObject({
  code: z.enum(["report_invalid", "detail_exhausted", "detail_in_progress"]),
  message: z.string().min(1),
});

export type AnywhereReport = z.infer<typeof anywhereReport>;
export type AnywhereCard = z.infer<typeof card>;
export type DetailError = z.infer<typeof detailErrors>;

export function anywhereReportAnswer(status: number, payload: unknown) {
  return status === 200 ? anywhereReport.safeParse(payload).data : upstreamError(status, payload);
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
