import { anywhereReportAnswer } from "../../../../lib/anywhere";
import { estimateRequest } from "../../../../lib/budget-estimate";
import { proxyBudget } from "../../../../lib/budget-proxy";
import { listCountry } from "../../../../lib/countries";

export async function POST(request: Request): Promise<Response> {
  return proxyBudget(request, {
    path: "/v1/anywhere-reports",
    body: estimateRequest().refine(({ destination }) => destination === null ||
      (process.env.ESTIMATE_PROVIDER !== "anthropic" && Boolean(listCountry(destination))), {
      path: ["destination"], message: "Enter a country for five city ideas or leave the destination blank.",
    }),
    timeout: 6_000,
    parseAnswer: anywhereReportAnswer,
  });
}
