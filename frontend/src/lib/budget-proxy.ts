import { auth } from "@clerk/nextjs/server";
import type { z } from "zod";
import { fieldErrors, unavailable } from "./budget-estimate";
import { log } from "../log";
import { loadSettings } from "../settings";

const unauthenticated = { code: "unauthenticated", message: "Sign in to get an estimate." };
const invalidBody = { code: "invalid_input", fields: [{ field: "body", message: "Check the trip details." }] };

async function readBody(request: Request, limit: number): Promise<unknown> {
  if (!request.body || Number(request.headers.get("content-length")) > limit) return undefined;
  const reader = request.body.getReader();
  const decoder = new TextDecoder("utf-8", { fatal: true });
  let received = 0;
  let json = "";
  try {
    for (;;) {
      const { done, value } = await reader.read();
      if (done) return JSON.parse(json + decoder.decode());
      received += value.byteLength;
      if (received > limit) {
        await reader.cancel();
        return undefined;
      }
      json += decoder.decode(value, { stream: true });
    }
  } finally {
    reader.releaseLock();
  }
}

type ProxyOptions = {
  path: string;
  body: z.ZodType;
  bodyLimit?: number;
  timeout: number;
  parseAnswer: (status: number, payload: unknown) => object | undefined;
};

export async function proxyBudget(request: Request, options: ProxyOptions): Promise<Response> {
  function answer(status: number, body: object, outcome: string, upstreamStatus = 0) {
    log("INFO", "khondi_web.budget", "budget estimate request", { outcome, upstream_status: upstreamStatus });
    return Response.json(body, { status, headers: { "Cache-Control": "no-store" } });
  }

  const session = await auth();
  const token = session.userId ? await session.getToken() : null;
  if (!token) return answer(401, unauthenticated, unauthenticated.code);

  // JSON prevents cross-origin pages from submitting a simple form request.
  const contentType = request.headers.get("content-type")?.split(";")[0]?.trim().toLowerCase();
  if (contentType !== "application/json") return answer(422, invalidBody, invalidBody.code);

  let payload: unknown;
  try {
    payload = await readBody(request, options.bodyLimit ?? 4 * 1024);
  } catch (error) {
    if (!(error instanceof SyntaxError || error instanceof TypeError)) throw error;
    return answer(422, invalidBody, invalidBody.code);
  }
  if (payload === undefined) return answer(422, invalidBody, invalidBody.code);

  const parsed = options.body.safeParse(payload);
  if (!parsed.success) {
    return answer(422, { code: "invalid_input", fields: fieldErrors(parsed.error.issues) }, "invalid_input");
  }

  const api = loadSettings().API_BASE_URL.replace(/\/+$/, "");
  let upstreamStatus = 0;
  try {
    const response = await fetch(`${api}${options.path}`, {
      method: "POST",
      cache: "no-store",
      redirect: "error",
      headers: { Authorization: `Bearer ${token}`, "content-type": "application/json" },
      body: JSON.stringify(parsed.data),
      signal: AbortSignal.timeout(options.timeout),
    });
    upstreamStatus = response.status;
    const result = options.parseAnswer(upstreamStatus, await response.json());
    if (result) {
      const outcome = "code" in result && typeof result.code === "string" ? result.code : "ok";
      return answer(outcome === "estimate_incomplete" ? 502 : upstreamStatus, result, outcome, upstreamStatus);
    }
  } catch (error) {
    if (!(error instanceof TypeError || error instanceof SyntaxError ||
      (error instanceof DOMException && ["AbortError", "TimeoutError"].includes(error.name)))) throw error;
  }
  return answer(503, unavailable, unavailable.code, upstreamStatus);
}
