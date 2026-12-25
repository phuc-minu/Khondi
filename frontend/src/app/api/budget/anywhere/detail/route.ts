import { anywhereDetailAnswer, detailSelection, reportTokenLimit } from "../../../../../lib/anywhere";
import { proxyBudget } from "../../../../../lib/budget-proxy";

export async function POST(request: Request): Promise<Response> {
  return proxyBudget(request, {
    path: "/v1/anywhere-details",
    body: detailSelection,
    bodyLimit: reportTokenLimit + 1024,
    timeout: 18_000,
    parseAnswer: anywhereDetailAnswer,
  });
}
