import AxeBuilder from "@axe-core/playwright";
import { expect, test, type Locator, type Page } from "@playwright/test";
import { completeEmailCodeSignIn, configuredTest, signedInTest } from "./clerk-fixtures";
import estimate from "./fixtures/budget-estimate.json";

const login = "/login?redirect_url=%2Fbudget";
const estimateTitle = "Get an AI trip estimate";
const originLabel = "Leaving from (U.S. city or airport)";
const budgetLabel = "Your total budget (USD)";

function dateIn(days: number): string {
  const date = new Date();
  date.setUTCDate(date.getUTCDate() + days);
  return date.toISOString().slice(0, 10);
}

async function fillTrip(page: Page, origin = "SFO", budget = "3000") {
  await page.getByLabel(originLabel).fill(origin);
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
  await expect(page.getByText("Sign in if prompted, then enter your trip details for a New Orleans estimate.")).toBeVisible();
  expect(await page.context().cookies()).toEqual([]);
  expect(requests.filter((request) => {
    const url = new URL(request);
    return url.origin !== new URL(page.url()).origin || (url.pathname !== "/plan" && !url.pathname.startsWith("/_next/static/"));
  })).toEqual([]);
});

configuredTest("protects the page and API, and sign-in returns to the blank budget form", async ({ page }) => {
  await page.goto("/budget");
  await expect(page).toHaveURL(login);
  const response = await page.request.post("/api/budget", { data: "broken", maxRedirects: 0 });
  expect(response.status()).toBe(401);
  expect(await response.json()).toEqual({ code: "unauthenticated", message: "Sign in to get an estimate." });

  await demoResults(page);
  const link = page.getByRole("link", { name: estimateTitle });
  await tabTo(page, link);
  await page.keyboard.press("Enter");
  await expect(page).toHaveURL(login);
  await completeEmailCodeSignIn(page);
  await expect(page).toHaveURL("/budget");
  await expect(page.getByLabel(originLabel)).toBeEmpty();
  await expect(page.getByLabel(budgetLabel)).toBeEmpty();
});

signedInTest("estimates below, at and above budget and retains the trip when editing", async ({ page }) => {
  await page.getByRole("link", { name: estimateTitle }).click();
  await expect(page).toHaveURL("/budget");
  for (const [budget, comparison] of [
    ["2900", "Over budget by $100"], ["3000", "On budget"], ["3375", "Under budget by $375"],
  ] as const) {
    const origin = budget === "3375" ? "Chicago" : "SFO";
    await fillTrip(page, origin, budget);
    await submit(page);
    const table = page.getByRole("table", { name: "Estimated trip costs" });
    await expect(table.locator("tbody tr")).toHaveCount(6);
    for (const line of estimate.lines) {
      await expect(table.getByRole("row", { name: new RegExp(line.category) })).toContainText(line.basis);
    }
    await expect(table.getByRole("row", { name: /Estimated trip total/ })).toContainText("$3,000");
    await expect(table.getByText(estimate.label)).toBeVisible();
    await expect(page.getByText(comparison, { exact: true })).toBeVisible();
    for (const text of [...estimate.assumptions, ...estimate.not_included]) {
      await expect(page.getByText(text, { exact: true })).toBeVisible();
    }
    await page.getByRole("button", { name: "Change trip details" }).click();
    await expect(page.getByLabel(originLabel)).toBeFocused();
    await expect(page.getByLabel(originLabel)).toHaveValue(origin);
    await expect(page.getByLabel(budgetLabel)).toHaveValue(budget);
  }
});

signedInTest("keeps keyboard, focus and axe behavior usable through validation, submission and result", async ({ page }) => {
  await page.setViewportSize({ width: 320, height: 800 });
  await page.goto("/budget");
  await checkLayout(page);
  await submit(page);
  await expect(page.getByLabel(originLabel)).toHaveAccessibleDescription("Enter a U.S. city or airport using 2 to 80 characters.");
  await expect(page.getByLabel("Start date")).toHaveAttribute("aria-invalid", "true");
  await expect(page.getByLabel("End date")).toHaveAttribute("aria-invalid", "true");
  await expect(page.getByLabel(budgetLabel)).toHaveAttribute("aria-invalid", "true");
  await checkLayout(page);

  await tabTo(page, page.getByLabel(originLabel));
  await page.keyboard.type("SFO");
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
  await expect(page.getByLabel("Start date")).toHaveValue(dateIn(2));
  await expect(page.getByLabel("End date")).toHaveValue(dateIn(5));
  await expect(page.getByLabel("Adults")).toHaveValue("3");
  await expect(page.getByLabel("Children")).toHaveValue("1");
  await expect(page.getByLabel(budgetLabel)).toHaveValue("3000");
  await expect(page.getByRole("table")).toHaveCount(0);
  await expect(page).toHaveURL("/budget");
});
