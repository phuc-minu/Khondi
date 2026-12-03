import { auth } from "@clerk/nextjs/server";
import { estimateRequest, fieldErrors, unavailable, upstreamAnswer } from "../../../lib/budget-estimate";
import { log } from "../../../log";
import { loadSettings } from "../../../settings";

const unauthenticated = { code: "unauthenticated", message: "Sign in to get an estimate." };
const invalidBody = { code: "invalid_input", fields: [{ field: "body", message: "Check the trip details." }] };

export async function POST(request: Request): Promise<Response> {
  function answer(status: number, body: object, outcome: string, upstreamStatus = 0) {
    log("INFO", "khondi_web.budget", "budget estimate request", { outcome, upstream_status: upstreamStatus });
    return Response.json(body, { status, headers: { "Cache-Control": "no-store" } });
  }

  const session = await auth();
  const token = session.userId ? await session.getToken() : null;
  if (!token) return answer(401, unauthenticated, unauthenticated.code);

  // Requiring JSON prevents cross-origin pages from submitting a simple form request.
  const contentType = request.headers.get("content-type")?.split(";")[0]?.trim().toLowerCase();
  if (contentType !== "application/json") return answer(422, invalidBody, invalidBody.code);

  let payload: unknown;
  try {
    payload = await request.json();
  } catch (error) {
    if (!(error instanceof SyntaxError)) throw error;
    return answer(422, invalidBody, invalidBody.code);
  }

  const trip = estimateRequest().safeParse(payload);
  if (!trip.success) {
    return answer(422, { code: "invalid_input", fields: fieldErrors(trip.error.issues) }, "invalid_input");
  }

  const api = loadSettings().API_BASE_URL.replace(/\/+$/, "");
  let upstreamStatus = 0;
  try {
    const response = await fetch(`${api}/v1/budget-estimates`, {
      method: "POST",
      redirect: "error",
      headers: { Authorization: `Bearer ${token}`, "content-type": "application/json" },
      body: JSON.stringify(trip.data),
      signal: AbortSignal.timeout(45_000),
    });
    upstreamStatus = response.status;
    const result = upstreamAnswer(upstreamStatus, await response.json());
    if (result) return answer(upstreamStatus, result, "code" in result ? result.code : "ok", upstreamStatus);
  } catch (error) {
    if (!(error instanceof TypeError || error instanceof SyntaxError ||
      (error instanceof DOMException && ["AbortError", "TimeoutError"].includes(error.name)))) throw error;
  }

  return answer(503, unavailable, unavailable.code, upstreamStatus);
}
