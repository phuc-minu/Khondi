import { expect, test } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import { signedInTest } from "./clerk-fixtures";

const example = "/trips/new-orleans-example";
const routes = ["/home", "/about", example, "/plan"];
const footerSentence = "Phrundi uses cookies only to keep you signed in. No analytics.";

test.describe("site shell", () => {
  test("public pages have accessible landmarks without third-party or estimate requests @public", async ({ page, context }) => {
    const requests = new Set<string>();
    page.on("request", (request) => requests.add(request.url()));
    for (const path of ["/about", example, "/plan"]) {
      expect((await page.goto(path))?.status()).toBe(200);
      await page.waitForLoadState("networkidle");
      const urls = [...requests].map((url) => new URL(url));
      expect([...new Set(urls.map(({ origin }) => origin))]).toEqual([new URL(page.url()).origin]);
      expect(urls.filter(({ pathname }) => pathname.startsWith("/api/") || pathname === "/v1/budget-estimates")).toEqual([]);
      expect(await context.cookies()).toEqual([]);
      await expect(page.locator('script[src*="clerk"]')).toHaveCount(0);
      if ((page.viewportSize()?.width ?? 900) < 900) await page.getByRole("button", { name: "Menu" }).click();
      await expect(page.getByRole("navigation", { name: "Main" })).toBeVisible();
      await expect(page.getByRole("main")).toHaveAttribute("id", "main");
      await expect(page.getByRole("link", { name: "Home" }).first()).toHaveAttribute("href", "/home");
      await expect(page.getByText(footerSentence)).toBeVisible();
      await expect(page.getByText("© 2026 Phrundi")).toBeVisible();
      const result = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]).analyze();
      expect(result.violations).toEqual([]);
    }
  });

  signedInTest("skip link moves focus to main", async ({ page }) => {
    await page.goto("/home");
    await page.keyboard.press("Tab");
    await expect(page.getByRole("link", { name: "Skip to main content" })).toBeFocused();
    await page.keyboard.press("Enter");
    await expect(page.getByRole("main")).toBeFocused();
  });

  signedInTest("keeps the tagline out of main content and serves the local icon", async ({ page, request }) => {
    for (const path of routes) {
      await page.goto(path);
      await expect(page.getByRole("main").getByText("Your budget, your trip")).toHaveCount(0);
      await expect(page.locator("link[rel=icon]")).toHaveAttribute("href", "/phrundi.svg");
    }
    expect((await request.get("/phrundi.svg")).status()).toBe(200);
    await page.goto("/home");
    await expect(page.getByRole("heading", { level: 1 })).toHaveText("Plan the right trip for your budget");
  });

  signedInTest("aligns header, main content and footer at all widths without overflow", async ({ page }) => {
    for (const width of [1280, 768, 375, 320]) {
      await page.setViewportSize({ width, height: width === 320 ? 640 : 800 });
      const expectedLeft = Math.max((width - 1120) / 2, width >= 768 ? 32 : 16);
      for (const path of routes) {
        await page.goto(path);
        if (width < 900) await expect(page.getByRole("button", { name: "Menu" })).toBeVisible();
        const leadingContent = page.locator("header a:first-child > svg, main h1, footer p:first-child > svg");
        const leftEdges = await leadingContent.evaluateAll((elements) => elements.map((element) => element.getBoundingClientRect().left));
        expect(leftEdges, `${path} at ${width}px`).toEqual([expectedLeft, expectedLeft, expectedLeft]);
        expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(width);
      }
    }
  });

  test("is sticky and gives the skip target the header clearance", async ({ page }) => {
    await page.setViewportSize({ width: 1280, height: 600 });
    await page.emulateMedia({ reducedMotion: "reduce" });
    await page.goto(example);
    const header = page.getByRole("banner");
    const height = await header.evaluate((element) => element.getBoundingClientRect().height);
    await expect(page.getByRole("main")).toHaveCSS("scroll-margin-top", `${height}px`);
    await page.evaluate(() => window.scrollTo(0, 500));
    expect(await page.evaluate(() => window.scrollY)).toBe(500);
    expect(await header.evaluate((element) => element.getBoundingClientRect().top)).toBe(0);
    await expect(header.getByRole("link", { name: "Start planning" })).toHaveCSS("min-height", "48px");
  });

  signedInTest("menu works by click and keyboard and restores focus on close and navigation", async ({ page }) => {
    await page.setViewportSize({ width: 320, height: 640 });
    await page.goto("/home");
    const trigger = page.getByRole("button", { name: "Menu" });
    const menu = page.locator("#header-menu");
    await expect(trigger).toHaveAttribute("aria-controls", "header-menu");
    await expect(trigger).toHaveAttribute("aria-expanded", "false");
    await expect(menu).toBeHidden();
    await trigger.click();
    await expect(trigger).toHaveAttribute("aria-expanded", "true");
    await trigger.click();
    await expect(menu).toBeHidden();
    await trigger.press("Enter");
    for (const name of ["Home", "Example trip", "How it works", "About", "Start planning"]) {
      await page.keyboard.press("Tab");
      await expect(menu.getByRole("link", { name, exact: true })).toBeFocused();
    }
    const boxes = await page.locator("header a:visible, header button:visible, footer a:visible").evaluateAll((targets) =>
      targets.map((target) => {
        const { left, right, width, height } = target.getBoundingClientRect();
        return { left, right, width, height };
      })
    );
    for (const box of boxes) {
      expect(box.width).toBeGreaterThanOrEqual(44);
      expect(box.height).toBeGreaterThanOrEqual(44);
      expect(box.left).toBeGreaterThanOrEqual(0);
      expect(box.right).toBeLessThanOrEqual(320);
    }
    await page.keyboard.press("Escape");
    await expect(menu).toBeHidden();
    await expect(trigger).toBeFocused();
    await expect(trigger).toHaveAttribute("aria-expanded", "false");
    await trigger.press("Space");
    await menu.getByRole("link", { name: "Start planning" }).click();
    await expect(page).toHaveURL("/plan");
    await expect(menu).toBeHidden();
    await expect(trigger).toBeFocused();
    await trigger.click();
    await expect(menu.locator('[aria-current="page"]')).toHaveCount(0);
  });

  signedInTest("keeps the navigation visible without JavaScript", async ({ browser, baseURL, page: signedInPage }) => {
    const storageState = await signedInPage.context().storageState();
    const page = await browser.newPage({ baseURL, storageState, javaScriptEnabled: false, viewport: { width: 320, height: 640 } });
    try {
      await page.goto("/home");
      await expect(page.getByRole("button", { name: "Menu" })).toHaveCount(0);
      await expect(page.getByRole("navigation", { name: "Main" })).toBeVisible();
      await page.getByRole("banner").getByRole("link", { name: "Start planning" }).click();
      await expect(page).toHaveURL("/plan");
    } finally {
      await page.close();
    }
  });

  signedInTest("disables smooth scrolling and button transitions for reduced motion", async ({ page }) => {
    await page.setViewportSize({ width: 1280, height: 800 });
    await page.goto("/home");
    const cta = page.getByRole("banner").getByRole("link", { name: "Start planning" });
    await expect(page.locator("html")).toHaveCSS("scroll-behavior", "smooth");
    await expect(cta).toHaveCSS("transition-property", "background-color, color");
    await page.emulateMedia({ reducedMotion: "reduce" });
    await expect(page.locator("html")).toHaveCSS("scroll-behavior", "auto");
    await expect(cta).toHaveCSS("transition-property", "none");
  });
});

test("public pages use Phrundi in the shell and omit the old name @public", async ({ page, request }) => {
  for (const path of ["/about", "/trips/new-orleans-example", "/plan", "/sign-in-unavailable"]) {
    await page.goto(path);
    const banner = page.getByRole("banner");
    const brand = banner.getByRole("link", { name: "Phrundi Your budget, your trip", exact: true });
    await expect(brand).toBeVisible();
    await expect(brand).toHaveAttribute("href", "/home");
    await expect(brand.locator("svg")).toHaveAttribute("aria-hidden", "true");
    await expect(page.getByRole("contentinfo").locator("svg")).toHaveAttribute("aria-hidden", "true");
    await expect(page.locator('link[rel="icon"]')).toHaveAttribute("href", "/phrundi.svg");
    await expect(page.locator("body")).not.toContainText(/Khondi/i, { useInnerText: true });
    await expect(page).not.toHaveTitle(/Khondi/i);
    expect(await page.locator('meta[name="description"]').getAttribute("content")).not.toMatch(/Khondi/i);
    expect(await page.locator("body").ariaSnapshot()).not.toMatch(/Khondi/i);
  }
  const icon = await request.get("/phrundi.svg");
  expect(icon.ok()).toBe(true);
  expect(icon.headers()["content-type"]).toContain("image/svg+xml");
  expect(await icon.text()).toContain("M10 24V8h6a5 5 0 0 1 0 10h-6");
});

test("Phrundi brand and menu fit on one row at 320px @public", async ({ page }) => {
  await page.setViewportSize({ width: 320, height: 640 });
  await page.goto("/about");
  const brand = page.getByRole("link", { name: "Phrundi Your budget, your trip", exact: true });
  const menu = page.getByRole("button", { name: "Menu" });
  await expect(menu).toBeVisible();
  const brandBox = await brand.boundingBox();
  const menuBox = await menu.boundingBox();
  if (!brandBox || !menuBox) throw new Error("Expected visible brand and menu controls.");
  expect(brandBox.x + brandBox.width).toBeLessThanOrEqual(menuBox.x);
  expect(brandBox.y + brandBox.height / 2).toBeCloseTo(menuBox.y + menuBox.height / 2, 0);
  for (const box of [brandBox, menuBox]) {
    expect(box.width).toBeGreaterThanOrEqual(44);
    expect(box.height).toBeGreaterThanOrEqual(44);
    expect(box.x + box.width).toBeLessThanOrEqual(320);
  }
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(320);
  await page.keyboard.press("Tab");
  await page.keyboard.press("Tab");
  await expect(brand).toBeFocused();
  await expect(brand).toHaveCSS("outline-style", "solid");
  await page.keyboard.press("Tab");
  await expect(menu).toBeFocused();
  await expect(menu).toHaveCSS("outline-style", "solid");
  await page.keyboard.press("Enter");
  await expect(menu).toHaveAttribute("aria-expanded", "true");
  await page.keyboard.press("Tab");
  await page.keyboard.press("Escape");
  await expect(menu).toBeFocused();
  await expect(menu).toHaveAttribute("aria-expanded", "false");
});
