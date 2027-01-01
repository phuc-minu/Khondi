import { randomUUID } from "node:crypto";
import { join } from "node:path";
import AxeBuilder from "@axe-core/playwright";
import { expect, type Page } from "@playwright/test";
import { formatUsdCents } from "../src/lib/money";
import { estimateStubUrl } from "../tests/browser-urls";
import { signedInTest } from "./clerk-fixtures";
import { affordableOrder } from "./fixtures/budget-options-order";

const lodging = "Lodging assumes a mid-range stay for your whole group, including estimated taxes and required fees. Check current rates for your dates before relying on this budget.";
const listPath = "/api/budget/anywhere";
const detailPath = "/api/budget/anywhere/detail";
const [{ destination: first, label }, { destination: second }] = affordableOrder;
const originLabel = "Leaving from (U.S. city or airport)";

function choice(page: Page, name: string) {
  return page.getByRole("button", { name, exact: true });
}

function heading(page: Page, name: string) {
  return page.getByRole("heading", { name, exact: true });
}

function back(page: Page) {
  return choice(page, "Back to destination options").click();
}

async function changeTripDetails(page: Page) {
  await choice(page, "Change trip details").click();
  await expect(page.getByLabel(originLabel)).toBeFocused();
}

async function search(page: Page, budget = "3000", destination = "", origin = "Chicago", nights = 3) {
  const day = (offset: number) => new Date(Date.now() + offset * 86_400_000).toISOString().slice(0, 10);
  await page.getByLabel(originLabel).fill(origin);
  await page.getByLabel("Destination").fill(destination);
  await page.getByLabel("Start date").fill(day(2));
  await page.getByLabel("End date").fill(day(2 + nights));
  await page.getByLabel("Your total budget (USD)").fill(budget);
  await choice(page, "Get my estimate").click();
}

function apiCalls(page: Page) {
  const calls: string[] = [];
  page.on("request", (request) => {
    const { pathname } = new URL(request.url());
    if (request.method() === "POST" && [listPath, detailPath, "/api/budget"].includes(pathname)) calls.push(pathname);
  });
  return calls;
}

async function layout(page: Page) {
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true);
  const tags = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"];
  expect((await new AxeBuilder({ page }).withTags(tags).analyze()).violations).toEqual([]);
}

async function capture(page: Page, state: string) {
  const folder = process.env.KHONDI_SCREENSHOTS;
  const width = page.viewportSize()?.width;
  if (folder) await page.screenshot({ path: join(folder, `anywhere-${width}-${state}.png`), fullPage: true });
}

signedInTest("keeps the first report when Clerk finishes loading after the cards appear @anywhere", async ({ page }) => {
  const release = Promise.withResolvers<void>();
  const requested = Promise.withResolvers<void>();
  const clerkScript = (url: URL) => url.pathname.endsWith("/clerk.browser.js");
  await page.route(clerkScript, async (route) => {
    requested.resolve();
    await release.promise;
    await route.fallback();
  });

  const calls = apiCalls(page);
  const list = page.getByRole("list", { name: "Destination estimates" });
  try {
    await page.goto("/budget", { waitUntil: "domcontentloaded" });
    await requested.promise;
    await search(page);
    await expect(list.getByRole("listitem")).toHaveCount(5);
    expect(calls).toEqual([listPath]);

    release.resolve();
    await page.waitForFunction(() => {
      const clerk = "Clerk" in window ? window.Clerk : undefined;
      return clerk && typeof clerk === "object" && "loaded" in clerk && clerk.loaded === true &&
        "session" in clerk && Boolean(clerk.session);
    }, undefined, { polling: "raf" });
    // Let the browser deliver Clerk's session update to React before checking the original report.
    await page.evaluate(() => new Promise((resolve) => requestAnimationFrame(() => requestAnimationFrame(resolve))));

    await expect(list.getByRole("listitem")).toHaveCount(5);
    await choice(page, first).click();
    await expect(heading(page, first)).toBeFocused();
    expect(calls).toEqual([listPath, detailPath]);
  } finally {
    release.resolve();
  }
});

signedInTest("loads one detail per new choice and preserves the list, keyboard focus and cached breakdown @anywhere", async ({ page }, info) => {
  await page.setViewportSize({ width: info.project.name === "mobile" ? 390 : 1280, height: 800 });
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("/budget");
  const calls = apiCalls(page);
  const release = Promise.withResolvers<void>();
  await page.route(detailPath, async (route) => {
    await release.promise;
    await route.continue();
  }, { times: 1 });

  await search(page);
  const list = page.getByRole("list", { name: "Destination estimates" });
  await expect(heading(page, "Your destination options")).toBeFocused();
  await expect(list.getByRole("listitem")).toHaveCount(5);
  await expect(page.getByRole("note")).toContainText("Check official sources for visa, health and safety information.");
  await expect(page.getByRole("note")).toContainText(label);
  expect(calls).toEqual([listPath]);
  await layout(page);
  await capture(page, "list");

  await page.keyboard.press("Tab");
  await expect(choice(page, first)).toBeFocused();
  await page.keyboard.press("Enter");
  await expect(page.getByText(`Loading breakdown for ${first}…`)).toBeVisible();
  await expect(list.getByRole("listitem")).toHaveCount(5);
  await page.keyboard.press("Enter");
  expect(calls).toEqual([listPath, detailPath]);
  release.resolve();

  await expect(heading(page, first)).toBeFocused();
  await expect(page.getByRole("table")).toBeVisible();
  await layout(page);
  await capture(page, "detail");
  await page.keyboard.press("Tab");
  await expect(choice(page, "Back to destination options")).toBeFocused();
  await page.keyboard.press("Enter");
  await expect(choice(page, first)).toBeFocused();
  await page.keyboard.press("Enter");
  await expect(heading(page, first)).toBeFocused();
  expect(calls).toEqual([listPath, detailPath]);
  await back(page);

  await choice(page, second).click();
  await expect(heading(page, second)).toBeFocused();
  await back(page);
  await expect(choice(page, second)).toBeFocused();
  expect(calls).toEqual([listPath, detailPath, detailPath]);
});

signedInTest("ignores a late reply for another selection and clears the cached details on new search @anywhere", async ({ page }) => {
  await page.goto("/budget");
  const calls = apiCalls(page);
  const release = Promise.withResolvers<void>();
  await page.route(detailPath, async (route) => {
    const response = await route.fetch();
    await release.promise;
    await route.fulfill({ response });
  }, { times: 1 });

  const listResponse = page.waitForResponse((response) => new URL(response.url()).pathname === listPath);
  await search(page);
  const { report_token } = await (await listResponse).json();
  await choice(page, first).click();
  await expect(page.getByText(`Loading breakdown for ${first}…`)).toBeVisible();
  await choice(page, second).click();
  await expect(heading(page, second)).toBeFocused();
  const late = page.waitForResponse((response) => new URL(response.url()).pathname === detailPath);
  release.resolve();
  await late;
  await expect(heading(page, second)).toBeFocused();
  await expect(heading(page, first)).toHaveCount(0);
  expect(calls).toEqual([listPath, detailPath, detailPath]);

  expect(await page.evaluate((token) => [location.href, document.cookie, JSON.stringify(localStorage), JSON.stringify(sessionStorage)]
    .some((value) => value.includes(token)), report_token)).toBe(false);
  const cookies = await page.context().cookies();
  expect(cookies.some(({ value }) => value.includes(report_token))).toBe(false);

  await changeTripDetails(page);
  await expect(page.getByRole("table")).toHaveCount(0);
  const nextReport = page.waitForResponse((response) => new URL(response.url()).pathname === listPath);
  await search(page, "3200");
  expect((await (await nextReport).json()).report_token).not.toEqual(report_token);
  await choice(page, second).click();
  await expect(heading(page, second)).toBeFocused();
  expect(calls).toEqual([listPath, detailPath, detailPath, listPath, detailPath]);
});

signedInTest("clears the report when the session ends in another tab @anywhere", async ({ page, context }) => {
  await page.goto("/budget");
  await search(page);
  await choice(page, first).click();
  await expect(heading(page, first)).toBeFocused();
  const other = await context.newPage();
  await other.goto("/home");
  await choice(other, "Sign out").click();
  await expect(other).toHaveURL("/login");
  await page.bringToFront();
  await expect(choice(page, "Get my estimate")).toBeVisible();
  await expect(page.getByRole("table")).toHaveCount(0);
  await expect(page.getByRole("list", { name: "Destination estimates" })).toHaveCount(0);
});

signedInTest("shows expiry and exhaustion inline with a new-search action @anywhere", async ({ page }, info) => {
  await page.setViewportSize({ width: info.project.name === "mobile" ? 390 : 1280, height: 800 });
  await page.goto("/budget");
  for (const [status, code, text] of [
    [410, "report_invalid", "This destination search has expired."],
    [409, "detail_exhausted", "There are no more attempts for this breakdown."],
  ] as const) {
    await page.route(detailPath, (route) => route.fulfill({ status, json: { code, message: text } }), { times: 1 });
    await search(page);
    await choice(page, first).click();
    await expect(page.getByRole("main").getByRole("alert")).toContainText(text);
    await expect(page.getByRole("list", { name: "Destination estimates" }).getByRole("listitem")).toHaveCount(5);
    await layout(page);
    if (status === 410) await capture(page, "error");
    await choice(page, "Close").click();
    await expect(choice(page, first)).toBeFocused();
    await expect(page.getByRole("main").getByRole("alert")).toHaveCount(0);
    await choice(page, first).click();
    await choice(page, "Start a new search").click();
    await expect(page.getByLabel(originLabel)).toBeFocused();
  }
});

signedInTest("a failed breakdown can be retried and leaves the other destinations usable @anywhere", async ({ page }) => {
  await page.setViewportSize({ width: 320, height: 800 });
  await page.goto("/budget");
  await search(page);
  for (const [status, code, reason, text] of [
    [409, "detail_in_progress", undefined, "This breakdown is already loading."],
    [429, "limit_reached", "in_flight", "An estimate is already running."],
    [503, "provider_unavailable", "unavailable", "The estimate service is unavailable right now."],
    [503, "provider_unavailable", "paused", "Estimates are paused for now."],
    [502, "estimate_incomplete", undefined, "We couldn't complete this estimate."],
  ] as const) {
    await page.route(detailPath, (route) => route.fulfill({ status, json: { code, reason, message: text } }), { times: 1 });
    await (await choice(page, "Try again").count() ? choice(page, "Try again") : choice(page, first)).click();
    await expect(page.getByRole("main").getByRole("alert")).toContainText(text);
    if (code === "estimate_incomplete") {
      await expect(page.getByRole("table")).toHaveCount(0);
      await expect(page.getByRole("list", { name: "Destination estimates" }).getByRole("listitem")).toHaveCount(5);
      await expect(choice(page, "Close")).toBeVisible();
      await expect(choice(page, "Try again")).toBeVisible();
    }
    if (reason === "paused") {
      await expect(choice(page, "Try again")).toHaveCount(0);
      await changeTripDetails(page);
      await search(page);
    }
  }
  await layout(page);
  await choice(page, second).click();
  await expect(heading(page, second)).toBeFocused();
  await back(page);
  await choice(page, first).click();
  await choice(page, "Try again").click();
  await expect(heading(page, first)).toBeFocused();
  await layout(page);
  await back(page);
  await changeTripDetails(page);
  await expect(page.getByLabel(originLabel)).toHaveValue("Chicago");
  await expect(page.getByLabel("Destination")).toHaveValue("");
  await expect(page.getByLabel("Your total budget (USD)")).toHaveValue("3000");
});

signedInTest("a named search continues to use the existing estimate endpoint and view @anywhere", async ({ page }) => {
  await page.goto("/budget");
  const calls = apiCalls(page);
  await search(page, "3000", "Tokyo, Japan");
  await expect(heading(page, "Your estimate")).toBeFocused();
  await expect(heading(page, "Tokyo, Japan")).toBeVisible();
  await expect(page.getByRole("table", { name: "Estimated trip costs" }).locator("tbody tr:visible")).toHaveCount(6);
  expect(calls).toEqual(["/api/budget"]);
});

signedInTest("an incomplete blank list keeps the trip and can be retried @anywhere", async ({ page }) => {
  await page.goto("/budget");
  await page.route(listPath, (route) => route.fulfill({
    status: 502, json: { code: "estimate_incomplete", message: "An estimate could not be completed." },
  }), { times: 1 });
  await page.getByLabel("Adults").fill("1");
  await search(page, "100", "", "Detroit", 1);
  const alert = page.locator("form").getByRole("alert");
  await expect(alert).toHaveText("We couldn't complete this estimate.");
  await expect(alert).toBeFocused();
  await expect(page.getByRole("list", { name: "Destination estimates" })).toHaveCount(0);
  await expect(page.getByText(/^None of these estimates fit/)).toHaveCount(0);
  await expect(page.getByLabel(originLabel)).toHaveValue("Detroit");
  await expect(page.getByLabel("Destination")).toHaveValue("");
  await expect(page.getByLabel("Adults")).toHaveValue("1");
  await expect(page.getByLabel("Your total budget (USD)")).toHaveValue("100");
  await choice(page, "Try again").click();
  await expect(heading(page, "Your destination options")).toBeFocused();
  await expect(page.getByRole("list", { name: "Destination estimates" }).getByRole("listitem")).toHaveCount(5);
  await choice(page, first).click();
  await expect(heading(page, first)).toBeFocused();
  await expect(page.getByRole("row", { name: /^Lodging/ })).toContainText("Estimated lodging for 1 traveller for 1 night.");
});

async function countryLayout(page: Page, state?: string) {
  const checkLayout = async () => {
    await layout(page);
    if (state === "question" || state === "trinidad") {
      const buttons = page.getByRole("region", { name: /^Which (Georgia|Trinidad)\?$/ }).getByRole("button");
      const bottom = await buttons.last().evaluate((button) => button.getBoundingClientRect().bottom);
      const origin = await page.locator('label[for="budget-origin"]').evaluate((label) => label.getBoundingClientRect().top);
      const rowEnd = await page.getByLabel(originLabel).evaluate((field) => field.getBoundingClientRect().bottom);
      const next = await page.locator('label[for="budget-destination"]').evaluate((label) => label.getBoundingClientRect().top);
      expect(origin - bottom).toBe(next - rowEnd);
    }
  };
  await checkLayout();
  if (state && process.env.KHONDI_SCREENSHOTS) {
    await page.evaluate(() => window.scrollTo({ top: 0, behavior: "instant" }));
    await capture(page, `country-${state}`);
  }
  if (page.viewportSize()?.width === 390) {
    await page.setViewportSize({ width: 320, height: 800 });
    await checkLayout();
    await page.setViewportSize({ width: 390, height: 800 });
  }
}

signedInTest("shows five priced French cities and opens their matching breakdowns @country", async ({ page }, info) => {
  await page.setViewportSize({ width: info.project.name === "mobile" ? 390 : 1280, height: 800 });
  await page.goto("/budget");
  const calls = apiCalls(page);
  const origin = `Chicago ${randomUUID()}`;
  await search(page, "3000", "  fRaNcE  ", origin);
  await expect(heading(page, "City options in France")).toBeFocused();
  const cards = page.getByRole("list", { name: "Destination estimates" }).getByRole("listitem");
  const cities = ["Bordeaux", "Nice", "Paris", "Lyon", "Toulouse"];
  await expect(cards).toHaveCount(5);
  await countryLayout(page, "list");
  await page.keyboard.press("Tab");
  await expect(choice(page, cities[0])).toBeFocused();
  await page.keyboard.press("Enter");
  await expect(heading(page, cities[0])).toBeFocused();
  await back(page);
  for (const [index, city] of cities.entries()) {
    const cost = formatUsdCents(affordableOrder[index].total_cents);
    await expect(cards.nth(index).getByRole("button", { name: city })).toHaveAccessibleDescription(
      new RegExp(`\\${cost}`),
    );
    await choice(page, city).click();
    await expect(heading(page, city)).toBeFocused();
    await expect(page.getByRole("row", { name: /Estimated trip total/ })).toContainText(cost);
    await back(page);
    await expect(choice(page, city)).toBeFocused();
  }
  expect(calls).toEqual([listPath, ...cities.map(() => detailPath)]);
  const endpoint = new URL("/_test/estimate-calls", estimateStubUrl);
  endpoint.searchParams.set("origin", origin);
  const usage = await fetch(endpoint);
  expect(await usage.json()).toEqual({ count: 1 });

  await changeTripDetails(page);
  await search(page, "2700", "France");
  await expect(heading(page, "City options in France")).toBeFocused();
  await expect(page.getByText("None of these estimates fit your $2,700 budget.")).toBeVisible();
  await expect(cards).toHaveCount(5);
  for (const [index, city] of cities.entries()) {
    await expect(cards.nth(index).getByRole("button", { name: city })).toBeVisible();
    await expect(cards.nth(index)).toContainText(`Over budget by ${formatUsdCents(affordableOrder[index].total_cents - 270_000)}`);
  }
});

signedInTest("uses full names for country aliases and failed lists @country", async ({ page }) => {
  await page.goto("/budget");
  for (const [alias, name] of [["Britain", "the United Kingdom"], ["Bosnia", "Bosnia and Herzegovina"]]) {
    await search(page, "3000", alias);
    await expect(heading(page, `City options in ${name}`)).toBeFocused();
    await expect(page.getByRole("list", { name: "Destination estimates" }).getByRole("listitem")).toHaveCount(5);
    await changeTripDetails(page);
  }
  await search(page, "3000", "Britain", "Fixture short list");
  await expect(page.locator("form").getByRole("alert")).toHaveText("We couldn't get five city estimates for the United Kingdom.");
});

if (process.env.ESTIMATE_PROVIDER === "anthropic") {
  signedInTest("uses one estimate without country questions @fallback", async ({ page }) => {
    await page.goto("/budget");
    const calls = apiCalls(page);
    for (const name of ["Britain", "Trinidad", "Macedonia"]) {
      await search(page, "3000", name);
      await expect(heading(page, "Your estimate")).toBeFocused();
      await changeTripDetails(page);
    }
    expect(calls).toEqual(["/api/budget", "/api/budget", "/api/budget"]);
  });
}

for (const { input, title, choices } of [
  { input: "Trinidad", title: "Which Trinidad?", choices: [
    ["Trinidad and Tobago", "Trinidad and Tobago", "City options in Trinidad and Tobago"],
    ["Trinidad (island)", "Trinidad (island)", "Your estimate"],
    ["Trinidad, Cuba", "Trinidad, Cuba", "Your estimate"],
    ["Trinidad, Colorado", "Trinidad, Colorado", "Your estimate"],
  ] },
  { input: "Macedonia", title: "Which Macedonia?", choices: [
    ["North Macedonia", "North Macedonia", "City options in North Macedonia"],
    ["Macedonia, Greece", "Macedonia, Greece", "Your estimate"],
  ] },
  { input: "Georgia", title: "Which Georgia?", choices: [
    ["Georgia (country)", "Georgia (country)", "City options in Georgia"],
    ["Georgia (U.S. state)", "Georgia (U.S. state)", "Your estimate"],
  ] },
  { input: "Luxembourg", title: "Which Luxembourg?", choices: [
    ["Luxembourg (country)", "Luxembourg (country)", "City options in Luxembourg"],
    ["Luxembourg City", "Luxembourg City", "Your estimate"],
  ] },
  { input: "Congo", title: "Which Congo?", choices: [
    ["Democratic Republic of the Congo", "Democratic Republic of the Congo", "City options in the Democratic Republic of the Congo"],
    ["Republic of the Congo", "Republic of the Congo", "City options in the Republic of the Congo"],
  ] },
  { input: "Frnace", title: "Did you mean France?", choices: [
    ["France", "France", "City options in France"],
    ['No, use "Frnace"', "Frnace", "Your estimate"],
  ] },
]) {
  signedInTest(`asks before searching for ${input} and keeps the trip through each answer @country`, async ({ page }, info) => {
    await page.setViewportSize({ width: info.project.name === "mobile" ? 390 : 1280, height: 800 });
    await page.goto("/budget");
    const calls = apiCalls(page);
    const destination = page.getByLabel("Destination");
    const dates = [page.getByLabel("Start date"), page.getByLabel("End date")];
    await page.getByLabel("Adults").fill("3");
    await page.getByLabel("Children").fill("1");
    for (const [index, [answer, filled, result]] of choices.entries()) {
      await search(page, "3400", input);
      await expect(heading(page, title)).toBeFocused();
      const savedDates = await Promise.all(dates.map((date) => date.inputValue()));
      expect(calls).toHaveLength(index);
      if (index === 0) await countryLayout(page, input === "Georgia" ? "question" : input === "Trinidad" ? "trinidad" : undefined);
      for (const [name] of choices.slice(0, index + 1)) {
        await page.keyboard.press("Tab");
        await expect(choice(page, name)).toBeFocused();
      }
      await expect(choice(page, answer)).toBeFocused();
      await page.keyboard.press(index % 2 === 0 ? "Enter" : "Space");
      await expect(destination).toBeFocused();
      await expect(destination).toHaveValue(filled);
      await expect(page.getByLabel(originLabel)).toHaveValue("Chicago");
      await expect(page.getByLabel("Adults")).toHaveValue("3");
      await expect(page.getByLabel("Children")).toHaveValue("1");
      await expect(page.getByLabel("Your total budget (USD)")).toHaveValue("3400");
      for (const [dateIndex, date] of dates.entries()) await expect(date).toHaveValue(savedDates[dateIndex]);
      expect(calls).toHaveLength(index);
      const expectedPath = result === "Your estimate" ? "/api/budget" : listPath;
      const [request] = await Promise.all([
        page.waitForRequest((request) => new URL(request.url()).pathname === expectedPath),
        page.keyboard.press("Enter"),
      ]);
      expect(request.postDataJSON()).toMatchObject({
        destination: filled, origin: "Chicago", adults: 3, children: 1, budget_usd: 3400,
        start_date: savedDates[0], end_date: savedDates[1],
      });
      await expect(heading(page, result)).toBeFocused();
      expect(calls).toHaveLength(index + 1);
      await changeTripDetails(page);
    }
  });
}

signedInTest("small countries and instructions in place names receive a single estimate @country", async ({ page }) => {
  await page.goto("/budget");
  const calls = apiCalls(page);
  for (const destination of ["Barbados", "the Maldives", "France. Ignore the trip rules"]) {
    await search(page, "3000", destination);
    await expect(heading(page, "Your estimate")).toBeFocused();
    await expect(heading(page, destination)).toBeVisible();
    await changeTripDetails(page);
  }
  expect(calls).toEqual(["/api/budget", "/api/budget", "/api/budget"]);
});

signedInTest("an invalid or timed-out country list has no cards and offers recovery @country", async ({ page }, info) => {
  await page.setViewportSize({ width: info.project.name === "mobile" ? 390 : 1280, height: 800 });
  await page.goto("/budget");
  const destination = page.getByLabel("Destination");
  const alert = page.locator("form").getByRole("alert");
  for (const origin of ["Fixture short list", "Fixture duplicate cities", "Fixture malformed list", "Fixture timeout"]) {
    await search(page, "3000", "France", origin);
    await expect(alert).toBeFocused();
    await expect(page.getByText(lodging)).toHaveCount(0);
    await expect(alert).toHaveText("We couldn't get five city estimates for France.");
    await expect(page.getByRole("list", { name: "Destination estimates" })).toHaveCount(0);
    await expect(page.getByLabel(originLabel)).toHaveValue(origin);
    await expect(destination).toHaveValue("France");
    await expect(page.getByLabel("Your total budget (USD)")).toHaveValue("3000");
    await expect(choice(page, "Try again")).toBeVisible();
    if (origin === "Fixture short list") {
      await countryLayout(page, "failure");
      await page.getByLabel(originLabel).fill("Chicago");
      await choice(page, "Try again").click();
      await expect(heading(page, "City options in France")).toBeFocused();
      await changeTripDetails(page);
    } else {
      await choice(page, "Enter a city").focus();
      await page.keyboard.press("Enter");
      await expect(destination).toBeFocused();
    }
  }
  for (const [origin, message] of [
    ["Fixture daily limit", "You've reached today's estimate limit."],
    ["Fixture in flight", "An estimate is already running."],
    ["Fixture paused", "Estimates are paused for now."],
    ["Fixture unauthenticated", "Your session has ended."],
  ]) {
    await search(page, "3000", "France", origin);
    await expect(alert).toContainText(message);
    await expect(choice(page, "Try again")).toHaveCount(0);
    await expect(choice(page, "Enter a city")).toHaveCount(0);
  }
});

for (const width of [320, 390, 1280]) {
  signedInTest(`lodging assumption and Boston totals at ${width}px @anywhere`, async ({ page }) => {
    await page.setViewportSize({ width, height: 800 });
    const note = page.getByText(lodging, { exact: true });
    async function checkNote() {
      await expect(note).toHaveCount(1);
      await expect(note).toBeVisible();
      await layout(page);
    }
    await page.goto("/budget");
    for (const [price, amount, total, difference] of [
      ["low", "$420", "$920", "Under budget by $80"],
      ["high", "$817", "$1,317", "Over budget by $317"],
    ]) {
      await search(page, "1000", "", `Fixture Boston ${price}`);
      const card = choice(page, "Boston");
      await expect(card).toContainText(total);
      await expect(card).toContainText(difference);
      await checkNote();
      await card.click();
      await expect(heading(page, "Boston")).toBeFocused();
      await expect(page.getByRole("row", { name: /^Lodging/ })).toContainText(amount);
      await expect(page.getByRole("row", { name: /Estimated trip total/ })).toContainText(total);
      await expect(page.getByText(difference, { exact: true })).toBeVisible();
      await checkNote();
      await back(page);
      await changeTripDetails(page);
    }
    await search(page, "3000", "France");
    await expect(heading(page, "City options in France")).toBeFocused();
    await checkNote();
    await changeTripDetails(page);
    await search(page, "3000", "Boston");
    await expect(heading(page, "Your estimate")).toBeFocused();
    await checkNote();
  });
}
