import { join } from "node:path";
import AxeBuilder from "@axe-core/playwright";
import { expect, type Page } from "@playwright/test";
import { signedInTest } from "./clerk-fixtures";
import fixture from "./fixtures/budget-options.json";

const listPath = "/api/budget/anywhere";
const detailPath = "/api/budget/anywhere/detail";
const first = fixture.options[0].destination;
const second = fixture.options[1].destination;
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

async function search(page: Page, budget = "3000", destination = "") {
  const day = (offset: number) => new Date(Date.now() + offset * 86_400_000).toISOString().slice(0, 10);
  await page.getByLabel(originLabel).fill("Chicago");
  await page.getByLabel("Destination").fill(destination);
  await page.getByLabel("Start date").fill(day(2));
  await page.getByLabel("End date").fill(day(5));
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
  await expect(page.getByRole("note")).toContainText(fixture.options[0].label);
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

  await choice(page, "Change trip details").click();
  await expect(page.getByLabel(originLabel)).toBeFocused();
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
    if (reason === "paused") {
      await expect(choice(page, "Try again")).toHaveCount(0);
      await choice(page, "Change trip details").click();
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
