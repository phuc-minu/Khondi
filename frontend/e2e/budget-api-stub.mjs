import { randomUUID } from "node:crypto";
import { readFile } from "node:fs/promises";
import { createServer } from "node:http";

const fixture = async (name) => JSON.parse(await readFile(new URL(`./fixtures/${name}.json`, import.meta.url), "utf8"));
const estimate = await fixture("budget-estimate");
const estimates = await fixture("budget-options");
const errors = await fixture("budget-errors");
const reasons = [
  "Live music and historic architecture.",
  "Explore Costa Rica's markets.",
  "Walkable neighborhoods and live music.",
  "Fits your budget",
  "Historic trams and riverside walks.",
];
const calls = new Map();
const cityLists = new Map([
  ["britain", ["London", "Liverpool", "Bristol", "Glasgow", "Cardiff"]],
  ["bosnia", ["Sarajevo", "Mostar", "Tuzla", "Zenica", "Banja Luka"]],
  ["trinidad and tobago", ["Port of Spain", "San Fernando", "Arima", "Chaguanas", "Scarborough"]],
  ["north macedonia", ["Skopje", "Ohrid", "Bitola", "Prilep", "Tetovo"]],
  ["france", ["Paris", "Lyon", "Nice", "Bordeaux", "Toulouse"]],
  ["georgia (country)", ["Tbilisi", "Batumi", "Kutaisi", "Gori", "Telavi"]],
  ["luxembourg (country)", ["Luxembourg City", "Esch-sur-Alzette", "Differdange", "Dudelange", "Ettelbruck"]],
  ["democratic republic of the congo", ["Kinshasa", "Lubumbashi", "Kisangani", "Matadi", "Bukavu"]],
  ["republic of the congo", ["Brazzaville", "Pointe-Noire", "Dolisie", "Nkayi", "Ouesso"]],
]);
const countryOptions = [...cityLists.values()].map((cities) =>
  estimates.options.map((option, index) => ({ ...option, destination: cities[index] })));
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
  const list = url.pathname === "/v1/anywhere-reports";
  const detail = url.pathname === "/v1/anywhere-details";
  if (request.method !== "POST" || (!list && !detail && url.pathname !== "/v1/budget-estimates")) {
    send(404, {});
    return;
  }
  const chunks = [];
  for await (const chunk of request) chunks.push(chunk);
  const { origin, destination, budget_usd, adults, children, start_date, end_date, report_token, option_index } =
    JSON.parse(Buffer.concat(chunks).toString("utf8"));
  if (typeof origin === "string") calls.set(origin, (calls.get(origin) ?? 0) + 1);
  if (!/^Bearer \S+$/.test(request.headers.authorization ?? "")) {
    const denied = errors.find(({ body }) => body.code === "unauthenticated");
    send(denied.status, denied.body);
    return;
  }
  if (detail) {
    const [budget, , fixtureIndex, people, nights] = (report_token ?? "").split(/[._]/);
    const option = (countryOptions[Number(fixtureIndex)] ?? estimates.options).at(option_index);
    if (!option || !/^\d+\.[\w-]+_-?\d+_\d+_\d+$/.test(report_token ?? "")) {
      send(410, { code: "report_invalid", message: "This report is unavailable." });
      return;
    }
    send(200, compare(pricedOption(option, option_index, Number(people), Number(nights), Number(fixtureIndex)), Number(budget) * 100));
    return;
  }
  const match = cases.get(origin);
  const failure = errors.find(({ body }) => match === (body.reason ?? body.code));
  if (failure) {
    send(failure.status, failure.body);
    return;
  }
  const budget_cents = budget_usd * 100;
  if (list) {
    const countryIndex = [...cityLists.keys()].indexOf(destination?.toLowerCase());
    if (destination && countryIndex === -1) {
      const incomplete = errors.find(({ body }) => body.code === "estimate_incomplete");
      send(incomplete.status, incomplete.body);
      return;
    }
    const report_id = randomUUID();
    const people = adults + children;
    const nights = (Date.parse(end_date) - Date.parse(start_date)) / 86_400_000;
    const fixtureIndex = origin === "Fixture road trip" ? -2 :
      origin === "Fixture Boston low" ? -3 : origin === "Fixture Boston high" ? -4 : countryIndex;
    const options = (countryOptions[countryIndex] ?? estimates.options).map((option, option_index) => {
      const { destination, total_cents, difference_cents, status, label } =
        compare(pricedOption(option, option_index, people, nights, fixtureIndex), budget_cents);
      const reason = countryIndex === -1 ? reasons[option_index] : `Explore ${destination}.`;
      return { option_index, destination, reason, total_cents, difference_cents, status, label };
    }).sort(byBudget);
    if (origin === "Fixture short list") options.pop();
    if (origin === "Fixture duplicate cities") options[1].destination = options[0].destination;
    if (origin === "Fixture malformed list") options[0].reason = 42;
    send(200, {
      version: "anywhere-v1", currency: "USD", report_id, budget_cents, options,
      report_token: `${budget_usd}.${report_id}_${fixtureIndex}_${people}_${nights}`,
      expires_at: new Date(Date.now() + 30 * 60_000).toISOString(),
    });
    return;
  }
  const report = destination ? estimate : estimates;
  const options = report.options.map((option) => compare({ ...option, destination: destination ?? option.destination }, budget_cents)).sort(byBudget);
  send(200, { ...report, budget_cents, options });
}).listen(4304, "::1");

function anywhereOption(option, people, nights, roadTrip) {
  const travellers = `${people} ${people === 1 ? "traveller" : "travellers"}`;
  const stay = `${nights} ${nights === 1 ? "night" : "nights"}`;
  const airfare = option.lines.find((line) => line.category === "Flights")?.amount_cents ?? 0;
  const hasAirfare = !roadTrip && Math.round(airfare * people / 2) > 0;
  const lines = option.lines.map((line) => {
    const { category } = line;
    const essential = category === "Lodging" || category === "Food";
    let base = line.amount_cents;
    if (roadTrip && category === "Flights") base = 0;
    if (roadTrip && category === "Local transport") base += airfare;
    const amount_cents = Math.round(base * (essential ? people * nights / 6 : people / 2));
    const basis = {
      Flights: amount_cents ? `Estimated round-trip airfare for ${travellers}.` : "No airfare assumed.",
      Lodging: `Estimated lodging for ${travellers} for ${stay}.`,
      Food: `Estimated meals for ${travellers} across the trip.`,
      "Local transport": amount_cents
        ? (hasAirfare
          ? "Estimated ground transport for the trip, such as transfers and local travel."
          : "Estimated ground transport for getting there and back by road or rail, and getting around during the trip.")
        : "No ground transport costs assumed.",
      Activities: amount_cents ? "Estimated activities for the group." : "No paid activities assumed.",
      Other: amount_cents ? "Estimated additional trip expenses." : "No other expenses assumed.",
    }[category];
    if (roadTrip && category === "Local transport") {
      return { category, amount_cents, basis, explanation: "This is one estimate for both parts of the trip.",
        breakdown: [{ label: "Round trip and local travel", amount_cents }] };
    }
    return { category, amount_cents, basis, explanation: "The fixture uses an illustrative allowance for this category.",
      breakdown: [{ label: category, amount_cents }] };
  });
  return { ...option, lines, total_cents: lines.reduce((total, line) => total + line.amount_cents, 0),
    assumptions: ["Illustrative rates scaled for the group and stay."] };
}

function pricedOption(option, index, people, nights, fixtureIndex) {
  const result = anywhereOption(option, people, nights, fixtureIndex === -2);
  if (index !== 0 || fixtureIndex > -3) return result;
  const lines = result.lines.map((line) => {
    const amount_cents = line.category === "Lodging" ? (fixtureIndex === -3 ? 42000 : 81700) : 10000;
    return { ...line, amount_cents, breakdown: [{ label: line.category, amount_cents }] };
  });
  return { ...result, destination: "Boston", lines, total_cents: lines.reduce((sum, line) => sum + line.amount_cents, 0) };
}

function usd(cents) {
  return (cents / 100).toLocaleString("en-US", {
    style: "currency", currency: "USD", minimumFractionDigits: cents % 100 === 0 ? 0 : 2,
  });
}

function compare(option, budget) {
  const difference_cents = budget - option.total_cents;
  const status = difference_cents > 0 ? "under" : difference_cents < 0 ? "over" : "on";
  const difference = Math.abs(difference_cents);
  const summary = status === "on"
    ? `The estimated total matches your ${usd(budget)} budget.`
    : difference * 20 <= budget
      ? `The estimated total is close to your ${usd(budget)} budget, at ${usd(difference)} ${status}.`
      : `The estimated total is ${usd(difference)} ${status} your ${usd(budget)} budget.`;
  return { ...option, difference_cents, status, summary };
}

function byBudget(a, b) {
  return Number(a.difference_cents < 0) - Number(b.difference_cents < 0) || a.total_cents - b.total_cents;
}
