import { anywhereReportAnswer } from "../../../../lib/anywhere";
import { estimateRequest } from "../../../../lib/budget-estimate";
import { proxyBudget } from "../../../../lib/budget-proxy";

export async function POST(request: Request): Promise<Response> {
  return proxyBudget(request, {
    path: "/v1/anywhere-reports",
    body: estimateRequest().refine(({ destination }) => destination === null, {
      path: ["destination"], message: "Leave the destination blank for five ideas.",
    }),
    timeout: 6_000,
    parseAnswer: anywhereReportAnswer,
  });
}
