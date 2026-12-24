import { readFile } from "node:fs/promises";
import { createServer } from "node:http";

const fixture = async (name) => JSON.parse(await readFile(new URL(`./fixtures/${name}.json`, import.meta.url), "utf8"));
const estimate = await fixture("budget-estimate");
const estimates = await fixture("budget-options");
const errors = await fixture("budget-errors");
const calls = new Map();
const cases = new Map([
  ["Fixture unauthenticated", "unauthenticated"],
  ["Fixture auth not configured", "auth_not_configured"],
  ["Fixture invalid input", "invalid_input"],
  ["Fixture daily limit", "daily"],
  ["Fixture in flight", "in_flight"],
  ["Fixture paused", "paused"],
  ["Fixture timeout", "timeout"],
  ["Fixture rate limit", "rate_limited"],
  ["Fixture unavailable", "unavailable"],
  ["Fixture malformed", "estimate_incomplete"],
  ["Fixture bad schema", "estimate_incomplete"],
]);

createServer(async (request, response) => {
  function send(status, body) {
    response.writeHead(status, { "content-type": "application/json" });
    response.end(JSON.stringify(body));
  }
  const url = new URL(request.url ?? "/", "http://estimate-stub.test");
  if (request.method === "GET" && url.pathname === "/_test/estimate-calls") {
    send(200, { count: calls.get(url.searchParams.get("origin")) ?? 0 });
    return;
  }
  if (request.method !== "POST" || request.url !== "/v1/budget-estimates") {
    send(404, {});
    return;
  }
  const chunks = [];
  for await (const chunk of request) chunks.push(chunk);
  const { origin, destination, budget_usd } = JSON.parse(Buffer.concat(chunks).toString("utf8"));
  if (typeof origin === "string") calls.set(origin, (calls.get(origin) ?? 0) + 1);
  if (!/^Bearer \S+$/.test(request.headers.authorization ?? "")) {
    const denied = errors.find(({ body }) => body.code === "unauthenticated");
    send(denied.status, denied.body);
    return;
  }
  const match = cases.get(origin);
  const failure = errors.find(({ body }) => match === (body.reason ?? body.code));
  if (failure) {
    send(failure.status, failure.body);
    return;
  }
  const budget_cents = budget_usd * 100;
  const report = destination ? estimate : estimates;
  const options = report.options.map((option) => {
    const difference_cents = budget_cents - option.total_cents;
    const status = difference_cents > 0 ? "under" : difference_cents < 0 ? "over" : "on";
    return { ...option, destination: destination ?? option.destination, difference_cents, status };
  }).sort((a, b) => Math.abs(a.difference_cents) - Math.abs(b.difference_cents) || a.total_cents - b.total_cents);
  send(200, { ...report, budget_cents, options });
}).listen(4304, "::1");
