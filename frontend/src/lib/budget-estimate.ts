import { z } from "zod";

const chicago = new Intl.DateTimeFormat("en-CA", {
  timeZone: "America/Chicago", year: "numeric", month: "2-digit", day: "2-digit",
});
const dayMs = 86_400_000;
const date = z.iso.date({ error: "Enter a valid date." });

export function place(error: string, optional = false) {
  return z.string().trim().refine((value) => {
    const length = [...value].length;
    return (optional && length === 0) || (length >= 2 && length <= 80);
  }, error);
}

export function estimateRequest(now = new Date()) {
  return z.strictObject({
    origin: place("Enter a U.S. city or airport using 2 to 80 characters."),
    destination: place("Enter a destination using 2 to 80 characters.", true).nullish()
      .transform((value) => value && value.toLowerCase() !== "anywhere" ? value : null),
    start_date: date,
    end_date: date,
    adults: wholeNumber(1, 8, "Enter 1 to 8 adults."),
    children: wholeNumber(0, 6, "Enter 0 to 6 children."),
    budget_usd: wholeNumber(100, 100_000, "Enter a budget from $100 to $100,000 in whole dollars."),
  }).superRefine((trip, context) => {
    const start = Date.parse(trip.start_date);
    const parts = chicago.formatToParts(now);
    const part = (type: string) => parts.find((item) => item.type === type)?.value;
    const today = Date.parse(`${part("year")}-${part("month")}-${part("day")}`);
    const nights = (Date.parse(trip.end_date) - start) / dayMs;
    if (start < today || start > today + 365 * dayMs) {
      context.addIssue({ code: "custom", path: ["start_date"], message: "Choose a start date within the next 365 days." });
    }
    if (Number.isFinite(nights) && (nights < 1 || nights > 14)) {
      context.addIssue({ code: "custom", path: ["end_date"], message: "Choose a trip of 1 to 14 nights." });
    }
  });
}

function wholeNumber(min: number, max: number, error: string) {
  return z.number({ error }).int({ error }).min(min, { error }).max(max, { error });
}

const categories = ["Flights", "Lodging", "Food", "Local transport", "Activities", "Other"] as const;
const textUpTo = (max: number) => z.string().refine((value) => value.length > 0 && [...value].length <= max);
const shortText = textUpTo(200);
export const timestamp = z.iso.datetime({ offset: true });
export const cents = z.number().int().nonnegative();
const estimateLine = z.strictObject({
  category: z.enum(categories),
  amount_cents: cents,
  basis: shortText,
  explanation: textUpTo(400),
  breakdown: z.array(z.strictObject({ label: textUpTo(80), amount_cents: cents })).min(1).max(6),
}).refine((line) => line.breakdown.reduce((sum, item) => sum + item.amount_cents, 0) === line.amount_cents);

export const costLabel = z.literal("AI estimate. Not a quote, a booking or a live price.");
export const budgetMatch = z.strictObject({
  total_cents: cents,
  difference_cents: z.number().int(),
  status: z.enum(["under", "on", "over"]),
});
export function destinationKey(destination: string) {
  return destination.normalize("NFKC").toLowerCase().replace(/\s+/gu, " ");
}

export const budgetOption = budgetMatch.extend({
  destination: place("Expected a destination using 2 to 80 characters."),
  summary: shortText,
  lines: z.array(estimateLine)
    .length(categories.length).refine((lines) => new Set(lines.map((line) => line.category)).size === categories.length),
  assumptions: z.array(shortText).min(1).max(8),
  not_included: z.array(shortText).max(8),
  generated_at: timestamp,
  label: costLabel,
});

export const budgetEstimate = z.strictObject({
  estimate_id: z.uuid(),
  currency: z.literal("USD"),
  budget_cents: cents,
  options: z.array(budgetOption),
}).refine(({ budget_cents, options }) => {
  if (options.length !== 1 && options.length !== 5) return false;
  const names = options.map(({ destination }) => destinationKey(destination));
  return new Set(names).size === options.length && options.every((option) => {
    const difference = budget_cents - option.total_cents;
    return option.lines.reduce((sum, line) => sum + line.amount_cents, 0) === option.total_cents
      && option.difference_cents === difference
      && option.status === (difference > 0 ? "under" : difference < 0 ? "over" : "on");
  });
});

const field = z.enum(["body", "origin", "destination", "start_date", "end_date", "adults", "children", "budget_usd", "option_index", "report_token"]);
const message = z.string().min(1);
export const budgetError = z.discriminatedUnion("code", [
  z.strictObject({ code: z.literal("unauthenticated"), message }),
  z.strictObject({ code: z.literal("auth_not_configured"), message }),
  z.strictObject({ code: z.literal("invalid_input"), message: message.optional(), fields: z.array(z.strictObject({ field, message })) }),
  z.discriminatedUnion("reason", [
    z.strictObject({ code: z.literal("limit_reached"), message, reason: z.literal("daily"), resets_at: timestamp }),
    z.strictObject({ code: z.literal("limit_reached"), message, reason: z.literal("in_flight") }),
  ]),
  z.strictObject({ code: z.literal("provider_unavailable"), message, reason: z.enum(["paused", "timeout", "rate_limited", "unavailable"]) }),
  z.strictObject({ code: z.literal("estimate_incomplete"), message }),
]);
export type BudgetError = z.infer<typeof budgetError>;
export type BudgetEstimate = z.infer<typeof budgetEstimate>;
export type BudgetOption = z.infer<typeof budgetOption>;

const errorStatus = {
  unauthenticated: 401, auth_not_configured: 503, invalid_input: 422,
  limit_reached: 429, provider_unavailable: 503, estimate_incomplete: 502,
};

export function upstreamAnswer(status: number, payload: unknown) {
  return status === 200 ? budgetEstimate.safeParse(payload).data : upstreamError(status, payload);
}

export function upstreamError(status: number, payload: unknown) {
  const error = budgetError.safeParse(payload).data;
  if (error?.message && errorStatus[error.code] === status) return error;
}

export const unavailable = {
  code: "provider_unavailable", reason: "unavailable", message: "The estimate service is unavailable right now.",
} satisfies BudgetError;
export const incomplete = {
  code: "estimate_incomplete", message: "We couldn't complete this estimate.",
} satisfies BudgetError;

export function fieldErrors(issues: readonly z.core.$ZodIssue[]): Extract<BudgetError, { code: "invalid_input" }>["fields"] {
  return issues.map((issue) => ({
    field: field.safeParse(issue.path[0]).data ?? "body",
    message: issue.path.length ? issue.message : "Check the trip details.",
  }));
}

export function failureMessage(error: BudgetError) {
  switch (error.code) {
    case "unauthenticated": return "Your session has ended. Sign in again to get your estimate.";
    case "invalid_input": return "Check the trip details.";
    case "limit_reached": return error.reason === "daily"
      ? "You've reached today's estimate limit."
      : "An estimate is already running. Wait for it to finish, then try again.";
    case "provider_unavailable": return error.reason === "paused"
      ? "Estimates are paused for now. Please try again later."
      : unavailable.message;
    case "auth_not_configured": return unavailable.message;
    case "estimate_incomplete": return incomplete.message;
  }
}
