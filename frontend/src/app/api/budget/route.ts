import { estimateRequest, upstreamAnswer } from "../../../lib/budget-estimate";
import { proxyBudget } from "../../../lib/budget-proxy";

export async function POST(request: Request): Promise<Response> {
  return proxyBudget(request, {
    path: "/v1/budget-estimates", body: estimateRequest(), timeout: 45_000, parseAnswer: upstreamAnswer,
  });
}
