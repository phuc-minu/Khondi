import { randomUUID } from "node:crypto";
import { setTimeout as delay } from "node:timers/promises";
import AxeBuilder from "@axe-core/playwright";
import { expect, test, type Locator, type Page } from "@playwright/test";
import { z } from "zod";
import { estimateStubUrl } from "../tests/browser-urls";
import { completeEmailCodeSignIn, configuredTest, signedInTest } from "./clerk-fixtures";
import estimateFixture from "./fixtures/budget-estimate.json";
import { affordableOrder } from "./fixtures/budget-options-order";
import { formatUsdCents } from "../src/lib/money";

const [estimate] = estimateFixture.options;
const login = "/login?redirect_url=%2Fbudget";
const estimateTitle = "Get an AI trip estimate";
const originLabel = "Leaving from (U.S. city or airport)";
const destination = "Tokyo, Japan";
const budgetLabel = "Your total budget (USD)";
const destinationHint = "Enter a city for one estimate or a country for five city ideas. Leave blank for five ideas anywhere.";

// The API category stays "Local transport"; the page must show "Ground transport".
function displayedCategory(category: string): string {
  return category === "Local transport" ? "Ground transport" : category;
}

function dateIn(days: number): string {
  const date = new Date();
  date.setUTCDate(date.getUTCDate() + days);
  return date.toISOString().slice(0, 10);
}

async function expectStubCalls(origin: string, count: number) {
  const endpoint = new URL("/_test/estimate-calls", estimateStubUrl);
  endpoint.searchParams.set("origin", origin);
  const response = await fetch(endpoint);
  expect(response.ok).toBe(true);
  expect(await response.json()).toEqual({ count });
}

async function expectDeniedEstimate(page: Page, headers: Record<string, string> = {}) {
  const origin = `Test City ${randomUUID()}`;
  const response = await fetch(new URL("/api/budget", page.url()), {
    method: "POST", redirect: "manual", headers: { "content-type": "application/json", ...headers },
    body: JSON.stringify({
      origin, destination, start_date: dateIn(2), end_date: dateIn(5),
      adults: 2, children: 0, budget_usd: 3000,
    }),
  });
  expect(response.status).toBe(401);
  expect(await response.json()).toEqual({ code: "unauthenticated", message: "Sign in to get an estimate." });
  await expectStubCalls(origin, 0);
}

async function expectLoginRedirect(page: Page, headers: Record<string, string>) {
  const response = await fetch(new URL("/budget", page.url()), { headers, redirect: "manual" });
  expect(response.status).toBe(307);
  expect(new URL(response.headers.get("location") ?? "", response.url).href).toBe(new URL(login, page.url()).href);
}

async function fillTrip(page: Page, origin = "SFO", budget = "3000", place = destination) {
  await page.getByLabel(originLabel).fill(origin);
  await page.getByLabel("Destination").fill(place);
  await page.getByLabel("Start date").fill(dateIn(2));
  await page.getByLabel("End date").fill(dateIn(5));
  await page.getByLabel(budgetLabel).fill(budget);
}

function submit(page: Page) {
  return page.getByRole("button", { name: "Get my estimate" }).click();
}

async function tabTo(page: Page, target: Locator) {
  for (let step = 0; step < 30; step++) {
    if (await target.evaluate((element) => element === document.activeElement)) break;
    await page.keyboard.press("Tab");
  }
  await expect(target).toBeFocused();
}

async function checkLayout(page: Page) {
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true);
  const tags = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"];
  expect((await new AxeBuilder({ page }).withTags(tags).analyze()).violations).toEqual([]);
}

async function demoResults(page: Page) {
  await page.goto("/plan?from=new-orleans-example");
  await page.getByRole("button", { name: "See what fits" }).click();
}

test("public demo offers a keyboard-reachable budget link without background requests", async ({ page }) => {
  const requests: string[] = [];
  page.on("request", (request) => requests.push(request.url()));
  await demoResults(page);
  const link = page.getByRole("link", { name: estimateTitle });
  await tabTo(page, link);
  await expect(link).toHaveAttribute("href", "/budget");
  await expect(page.getByText("Sign in if prompted, then enter your trip details to get an estimate.")).toBeVisible();
  expect(await page.context().cookies()).toEqual([]);
  expect(requests.filter((request) => {
    const url = new URL(request);
    return url.origin !== new URL(page.url()).origin || (url.pathname !== "/plan" && !url.pathname.startsWith("/_next/static/"));
  })).toEqual([]);
});

configuredTest("protects the page and API, and sign-in returns to the blank budget form", async ({ page }) => {
  await page.goto("/budget");
  await expect(page).toHaveURL(login);
  await expect(page.getByLabel("Email address")).toBeVisible();
  await expectDeniedEstimate(page);
  const invalid = { Authorization: "Bearer malformed-session" };
  await expectDeniedEstimate(page, invalid);
  await expectLoginRedirect(page, invalid);

  await demoResults(page);
  const link = page.getByRole("link", { name: estimateTitle });
  await tabTo(page, link);
  await page.keyboard.press("Enter");
  await expect(page).toHaveURL(login);
  await completeEmailCodeSignIn(page);
  await expect(page).toHaveURL("/budget");
  await expect(page.getByLabel(originLabel)).toBeEmpty();
  await expect(page.getByLabel("Destination")).toBeEmpty();
  await expect(page.getByLabel(budgetLabel)).toBeEmpty();
});

signedInTest("rejects an expired Clerk token before forwarding an estimate", async ({ page, context }) => {
  signedInTest.setTimeout(120_000);
  const cookies = await context.cookies(page.url());
  const session = cookies.find(({ name }) => name === "__session")
    ?? cookies.find(({ name }) => name.startsWith("__session_"));
  if (!session) throw new Error("The Clerk sign-in fixture did not set a session cookie.");
  const payload = Buffer.from(session.value.split(".")[1], "base64url").toString("utf8");
  const { exp } = z.object({ exp: z.number().int() }).parse(JSON.parse(payload));
  const headers = { Authorization: `Bearer ${session.value}` };
  // Send only the original token so Clerk cannot refresh it with the browser session.
  const home = await fetch(new URL("/home", page.url()), { headers, redirect: "manual" });
  expect(home.status).toBe(200);
  await delay(Math.max(0, exp * 1000 - Date.now() + 6000));
  await expectDeniedEstimate(page, headers);
  await expectLoginRedirect(page, headers);
});

signedInTest("estimates below, at and above budget and retains the trip when editing", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 800 });
  await page.getByRole("link", { name: estimateTitle }).click();
  await expect(page).toHaveURL("/budget");
  await checkLayout(page);
  for (const [budget, comparison, summary] of [
    ["2900", "Over budget by $100", "The estimated total is close to your $2,900 budget, at $100 over."],
    ["3000", "On budget", "The estimated total matches your $3,000 budget."],
    ["3375", "Under budget by $375", "The estimated total is $375 under your $3,375 budget."],
  ] as const) {
    const origin = budget === "3375" ? `Chicago ${randomUUID()}` : "SFO";
    await fillTrip(page, origin, budget);
    await submit(page);
    await expect(page.getByRole("heading", { name: destination, exact: true })).toBeVisible();
    await expect(page.getByRole("list", { name: "Destination estimates" })).toHaveCount(0);
    const table = page.getByRole("table", { name: "Estimated trip costs" });
    await expect(table.locator("tbody tr:visible")).toHaveCount(6);
    for (const line of estimate.lines) {
      const row = table.getByRole("row", { name: new RegExp(`^${displayedCategory(line.category)}`) });
      await expect(row).toContainText(line.basis);
    }
    await expect(table.getByRole("row", { name: /Estimated trip total/ })).toContainText("$3,000");
    await expect(table.getByText(estimate.label)).toBeVisible();
    await expect(page.getByText(comparison, { exact: true })).toBeVisible();
    await expect(page.getByText(summary, { exact: true })).toBeVisible();
    if (budget === "3375") {
      await expectStubCalls(origin, 1);
      await table.getByRole("button", { name: "Breakdown for Lodging" }).click();
      await expect(table.getByRole("heading", { name: "Illustrative breakdown" })).toBeVisible();
      await checkLayout(page);
    }
    for (const text of [...estimate.assumptions, ...estimate.not_included]) {
      await expect(page.getByText(text, { exact: true })).toBeVisible();
    }
    await page.getByRole("button", { name: "Change trip details" }).click();
    await expect(page.getByLabel(originLabel)).toBeFocused();
    await expect(page.getByLabel(originLabel)).toHaveValue(origin);
    await expect(page.getByLabel("Destination")).toHaveValue(destination);
    await expect(page.getByLabel(budgetLabel)).toHaveValue(budget);
  }
});

signedInTest("opens five destination ideas and returns to the same trip without another request", async ({ page }) => {
  await page.goto("/budget");
  for (const [width, place] of [[320, ""], [390, "Anywhere"]] as const) {
    await page.setViewportSize({ width, height: 800 });
    const origin = `Options ${randomUUID()}`;
    await fillTrip(page, origin, "3000", place);
    await submit(page);
    const heading = page.getByRole("heading", { name: "Your destination options" });
    await expect(heading).toBeFocused();
    const cards = page.getByRole("list", { name: "Destination estimates" }).getByRole("listitem");
    await expect(cards).toHaveCount(5);
    for (const [index, option] of affordableOrder.entries()) {
      const card = cards.nth(index);
      const button = card.getByRole("button", { name: option.destination });
      await expect(button).toBeVisible();
      await expect(card).toContainText(formatUsdCents(option.total_cents));
      await page.keyboard.press("Tab");
      await expect(button).toBeFocused();
    }
    const disclosure = page.getByRole("note");
    await expect(disclosure).toContainText(affordableOrder[0].label);
    await expect(disclosure).toContainText("Check official sources for visa, health and safety information.");
    await expect(cards.first()).toContainText("Under budget by $200");
    await expect(cards.nth(2)).toContainText("On budget");
    await expect(cards.nth(3)).toContainText("Over budget by $50");
    await expect(page.getByText(/^None of these estimates fit/)).toHaveCount(0);
    await checkLayout(page);

    const selected = affordableOrder[0];
    const choice = cards.first().getByRole("button", { name: selected.destination });
    for (const option of affordableOrder.slice(0, -1).reverse()) {
      await page.keyboard.press("Shift+Tab");
      await expect(cards.getByRole("button", { name: option.destination })).toBeFocused();
    }
    await page.keyboard.press("Enter");
    await expect(page.getByRole("heading", { name: selected.destination, exact: true })).toBeFocused();
    const table = page.getByRole("table", { name: "Estimated trip costs" });
    await expect(table.getByRole("row", { name: /Estimated trip total/ })).toContainText(formatUsdCents(selected.total_cents));
    await expect(page.getByText("Check official sources for visa, health and safety information.")).toBeVisible();
    const back = page.getByRole("button", { name: "Back to destination options" });
    await checkLayout(page);
    await tabTo(page, back);
    await page.keyboard.press("Enter");
    await expect(choice).toBeFocused();
    await expect(cards).toHaveCount(5);
    await expectStubCalls(origin, 1);
    await page.getByRole("button", { name: "Change trip details" }).click();
    await expect(page.getByLabel(originLabel)).toBeFocused();
    await expect(page.getByLabel(originLabel)).toHaveValue(origin);
    await expect(page.getByLabel("Destination")).toHaveValue(place);
    await expect(page.getByLabel(budgetLabel)).toHaveValue("3000");
    await expect(page.getByLabel("Start date")).toHaveValue(dateIn(2));
  }
});

signedInTest("shows large overages and opens a card whose money reason is hidden", async ({ page }, info) => {
  const widths = info.project.name === "mobile" ? [320, 390] : [1280];
  await page.setViewportSize({ width: widths[0], height: 800 });
  await page.goto("/budget");
  await fillTrip(page, "Fixture road trip", "100", "Anywhere");
  await submit(page);
  await expect(page.getByRole("heading", { name: "Your destination options" })).toBeFocused();
  const list = page.getByRole("list", { name: "Destination estimates" });
  const notice = page.getByText("None of these estimates fit your $100 budget.", { exact: true });
  await expect(notice).toBeVisible();
  await expect(notice.or(list).first()).toHaveText("None of these estimates fit your $100 budget.");
  const cards = list.getByRole("listitem");
  await expect(cards).toHaveCount(5);
  for (const [index, option] of affordableOrder.entries()) {
    const card = cards.nth(index);
    await expect(card.getByRole("button", { name: option.destination })).toBeVisible();
    await expect(card).toContainText(`Over budget by ${formatUsdCents(option.total_cents - 10_000)}`);
  }
  const selected = affordableOrder[0];
  const card = cards.first().getByRole("button", { name: selected.destination });
  await expect(card).toHaveAccessibleDescription("$2,800 · Over budget by $2,700");
  await expect(card).toHaveAttribute("aria-describedby", "price-3");
  await expect(page.getByText("Fits your budget", { exact: true })).toHaveCount(0);
  await expect(page.getByText("Walkable neighborhoods and live music.")).toBeVisible();
  await expect(page.getByText("Explore Costa Rica's markets.")).toBeVisible();
  for (const width of widths) {
    await page.setViewportSize({ width, height: 800 });
    await checkLayout(page);
    await tabTo(page, card);
    await page.keyboard.press("Enter");
    await expect(page.getByRole("heading", { name: selected.destination })).toBeFocused();
    await expect(page.getByText("The estimated total is $2,700 over your $100 budget.", { exact: true })).toBeVisible();
    await expect(page.getByRole("row", { name: /Estimated trip total/ })).toContainText("$2,800");
    await expect(page.getByRole("row", { name: /^Lodging/ })).toContainText("Estimated lodging for 2 travellers for 3 nights.");
    const ground = page.getByRole("row", { name: /^Ground transport/ });
    await expect(ground).toContainText("Estimated ground transport for getting there and back by road or rail, and getting around during the trip.");
    const groundBreakdown = ground.getByRole("button", { name: "Breakdown for Ground transport" });
    const back = page.getByRole("button", { name: "Back to destination options" });
    await page.keyboard.press("Tab");
    await expect(back).toBeFocused();
    await tabTo(page, groundBreakdown);
    await page.keyboard.press("Space");
    await expect(groundBreakdown).toHaveAttribute("aria-expanded", "true");
    await expect(page.getByText("This is one estimate for both parts of the trip.", { exact: true })).toBeVisible();
    await expect(page.getByRole("listitem").filter({ hasText: /^Round trip and local travel \$/ })).toBeVisible();
    await checkLayout(page);
    await page.keyboard.press("Enter");
    await expect(groundBreakdown).toHaveAttribute("aria-expanded", "false");
    await tabTo(page, back);
    await page.keyboard.press("Enter");
    await expect(card).toBeFocused();
  }
});

signedInTest("keeps keyboard, focus and axe behavior usable through validation, submission and result", async ({ page }) => {
  await page.setViewportSize({ width: 320, height: 800 });
  await page.goto("/budget");
  const destinationInput = page.getByRole("textbox", { name: "Destination" });
  await expect(destinationInput).toHaveAccessibleDescription(destinationHint);
  await checkLayout(page);
  await destinationInput.fill("x");
  await submit(page);
  await expect(page.locator("form").getByRole("alert")).toBeFocused();
  await expect(page.getByLabel(originLabel)).toHaveAccessibleDescription("Enter a U.S. city or airport using 2 to 80 characters.");
  await expect(destinationInput).toHaveAccessibleDescription(`${destinationHint} Enter a destination using 2 to 80 characters.`);
  await expect(page.getByLabel("Start date")).toHaveAttribute("aria-invalid", "true");
  await expect(page.getByLabel("End date")).toHaveAttribute("aria-invalid", "true");
  await expect(page.getByLabel(budgetLabel)).toHaveAttribute("aria-invalid", "true");
  await checkLayout(page);
  await destinationInput.clear();

  await tabTo(page, page.getByLabel(originLabel));
  await page.keyboard.type("SFO");
  await tabTo(page, destinationInput);
  await page.keyboard.type(destination);
  for (const [label, day] of [["Start date", 2], ["End date", 5]] as const) {
    const field = page.getByLabel(label);
    await tabTo(page, field);
    const [year, month, date] = dateIn(day).split("-");
    await page.keyboard.type(`${month}${date}${year}`);
    await expect(field).toHaveValue(dateIn(day));
  }
  await tabTo(page, page.getByLabel(budgetLabel));
  await page.keyboard.type("3000");
  await tabTo(page, page.getByRole("button", { name: "Get my estimate" }));

  let release = () => {};
  const gate = new Promise<void>((resolve) => { release = resolve; });
  await page.route("**/api/budget", async (route) => {
    expect(route.request().postDataJSON()).toMatchObject({ destination });
    await gate;
    await route.continue();
  });
  try {
    await page.keyboard.press("Enter");
    await expect(page.getByRole("button", { name: "Getting your estimate…" })).toBeDisabled();
    await expect(page.locator("form")).toHaveAttribute("aria-busy", "true");
    await checkLayout(page);
  } finally {
    release();
  }
  await expect(page.getByRole("heading", { name: "Your estimate" })).toBeFocused();
  await checkLayout(page);
  for (const line of estimate.lines) {
    const category = displayedCategory(line.category);
    const disclosure = page.getByRole("button", { name: `Breakdown for ${category}` });
    await tabTo(page, disclosure);
    await expect(disclosure).toHaveAttribute("aria-expanded", "false");
    await expect(page.getByText(line.explanation, { exact: true })).toBeHidden();
    await page.keyboard.press("Enter");
    await expect(disclosure).toHaveAttribute("aria-expanded", "true");
    await expect(disclosure).toBeFocused();
    await expect(page.getByRole("heading", { name: "Illustrative breakdown" })).toBeVisible();
    await expect(page.getByText(line.explanation, { exact: true })).toBeVisible();
    for (const item of line.breakdown) {
      const cost = (item.amount_cents / 100).toLocaleString("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 2, minimumFractionDigits: 0 });
      await expect(page.getByRole("listitem").filter({ hasText: item.label })).toContainText(cost);
    }
    await checkLayout(page);
    await page.keyboard.press("Space");
    await expect(disclosure).toHaveAttribute("aria-expanded", "false");
    await expect(page.getByText(line.explanation, { exact: true })).toBeHidden();
  }
});

signedInTest("renders upstream field and service errors without displaying an estimate", async ({ page }) => {
  await page.setViewportSize({ width: 320, height: 800 });
  await page.goto("/budget");
  for (const [origin, message, retry] of [
    ["Fixture invalid input", "Origin is invalid.", false],
    ["Fixture daily limit", "You've reached today's estimate limit.", false],
    ["Fixture in flight", "An estimate is already running. Wait for it to finish, then try again.", false],
    ["Fixture paused", "Estimates are paused for now. Please try again later.", false],
    ["Fixture unavailable", "The estimate service is unavailable right now.", true],
    ["Fixture timeout", "The estimate service is unavailable right now.", true],
    ["Fixture rate limit", "The estimate service is unavailable right now.", true],
    ["Fixture auth not configured", "The estimate service is unavailable right now.", true],
    ["Fixture malformed", "We couldn't complete this estimate.", true],
    ["Fixture unauthenticated", "Your session has ended. Sign in again to get your estimate.", false],
  ] as const) {
    await fillTrip(page, origin);
    await submit(page);
    await expect(page.locator("form").getByRole("alert")).toBeFocused();
    if (origin === "Fixture invalid input") {
      const inlineError = page.locator("#budget-origin-error");
      await expect(inlineError).toBeVisible();
      await expect(inlineError).toHaveText(message);
      await expect(page.getByLabel(originLabel)).toHaveAccessibleDescription(message);
      await expect(page.locator("form").getByRole("alert")).toHaveText(`Check the trip details. ${message}`);
    } else {
      await expect(page.getByText(message, { exact: origin !== "Fixture daily limit" })).toBeVisible();
    }
    await expect(page.getByRole("table")).toHaveCount(0);
    await expect(page.getByRole("button", { name: "Try again" })).toHaveCount(retry ? 1 : 0);
    if (origin === "Fixture daily limit") await expect(page.locator("time")).toHaveAttribute("datetime", "2026-12-04T00:00:00+00:00");
    await checkLayout(page);
  }
});

signedInTest("reports an expired session in the open form and keeps values in memory", async ({ page, context }) => {
  await page.goto("/budget");
  await fillTrip(page);
  await page.getByLabel("Adults").fill("3");
  await page.getByLabel("Children").fill("1");
  const otherTab = await context.newPage();
  await otherTab.goto("/home");
  await otherTab.getByRole("button", { name: "Sign out" }).click();
  await expect(otherTab).toHaveURL("/login");
  const [response] = await Promise.all([
    page.waitForResponse((response) =>
      new URL(response.url()).pathname === "/api/budget" && response.request().method() === "POST",
    ),
    submit(page),
  ]);
  expect(response.status()).toBe(401);
  await expect(page.getByText("Your session has ended. Sign in again to get your estimate.")).toBeVisible();
  await expect(page.getByRole("link", { name: "Sign in again" })).toHaveAttribute("href", login);
  await expect(page.getByLabel(originLabel)).toHaveValue("SFO");
  await expect(page.getByLabel("Destination")).toHaveValue(destination);
  await expect(page.getByLabel("Start date")).toHaveValue(dateIn(2));
  await expect(page.getByLabel("End date")).toHaveValue(dateIn(5));
  await expect(page.getByLabel("Adults")).toHaveValue("3");
  await expect(page.getByLabel("Children")).toHaveValue("1");
  await expect(page.getByLabel(budgetLabel)).toHaveValue("3000");
  await expect(page.getByRole("table")).toHaveCount(0);
  await expect(page).toHaveURL("/budget");
});
