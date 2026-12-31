import { expect, test } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

test.describe("about page", () => {
  test("has the title, one h1 and h2 sections in order", async ({ page }) => {
    const response = await page.goto("/about");
    expect(response?.status()).toBe(200);
    await expect(page).toHaveTitle("About — Phrundi");
    await expect(page.getByRole("heading", { level: 1 })).toHaveCount(1);
    await expect(page.getByRole("heading", { level: 1 })).toHaveText("About Phrundi");
    await expect(page.getByRole("heading", { level: 2 })).toHaveText([
      "Who it's for",
      "What makes it different",
      "How it works",
      "Where Phrundi is today",
    ]);
    await expect(page.getByText("Phrundi is in early development. This site shows one sample New Orleans trip with illustrative costs. Nothing here is a real-time price, a booking or a guarantee that a place is open or available. Phrundi doesn't sell or book travel. As live data sources are added, plans will show where their information came from and how current it is.")).toBeVisible();
    await expect(page.getByRole("list").filter({ hasText: "Set your budget" }).getByRole("listitem")).toHaveCount(3);
  });

  test("shows About in header and footer and marks it current", async ({ page }) => {
    await page.goto("/about");
    if ((page.viewportSize()?.width ?? 900) < 900) await page.getByRole("button", { name: "Menu" }).click();
    await expect(page.getByRole("navigation", { name: "Main" }).getByRole("link", { name: "About" })).toHaveAttribute("aria-current", "page");
    await expect(page.getByRole("navigation", { name: "Footer" }).getByRole("link", { name: "About" })).toBeVisible();
    await expect(page.getByRole("navigation", { name: "Main" }).getByRole("link", { name: "Home" })).not.toHaveAttribute("aria-current", "page");
  });

  test("links to the example trip", async ({ page }) => {
    await page.goto("/about");
    await page.getByRole("main").getByRole("link", { name: "See example trip" }).click();
    await expect(page).toHaveURL(/\/trips\/new-orleans-example$/);
    await expect(page.getByRole("heading", { level: 1 })).toHaveText("New Orleans for $3,000");
  });

  test("has no axe violations", async ({ page }) => {
    await page.goto("/about");
    const result = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]).analyze();
    expect(result.violations).toEqual([]);
  });

  test("has no horizontal overflow at 320px", async ({ page }) => {
    await page.setViewportSize({ width: 320, height: 640 });
    await page.goto("/about");
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true);
  });

  test("makes no cross-origin requests", async ({ page }) => {
    const origins = new Set<string>();
    page.on("request", (request) => origins.add(new URL(request.url()).origin));
    await page.goto("/about");
    await page.waitForLoadState("networkidle");
    expect([...origins]).toEqual([new URL(page.url()).origin]);
  });
});

test.describe("about layout", () => {
  for (const width of [320, 375, 768, 1280]) {
    test(`lays out the feature cards and hero at ${width}px`, async ({ page }) => {
      await page.setViewportSize({ width, height: 800 });
      await page.goto("/about");
      const cards = page.getByRole("list").filter({ hasText: "You set the total first" }).getByRole("listitem");
      await expect(cards).toHaveCount(3);
      const positions = await cards.evaluateAll((items) =>
        items.map((item) => {
          const { x, y } = item.getBoundingClientRect();
          return { x, y };
        })
      );
      expect(new Set(positions.map(({ x }) => x)).size).toBe(width < 768 ? 1 : 3);
      expect(new Set(positions.map(({ y }) => y)).size).toBe(width < 768 ? 3 : 1);

      const art = page.locator('[data-testid="about-hero-art"]');
      await expect(art).toHaveAttribute("aria-hidden", "true");
      if (width < 768) {
        await expect(art).toBeHidden();
      } else {
        await expect(art).toBeVisible();
        await expect(art.locator("svg")).toBeVisible();
      }
    });
  }

  test("keeps both About actions reachable at 320px", async ({ page }) => {
    await page.setViewportSize({ width: 320, height: 640 });
    await page.goto("/about");
    const main = page.getByRole("main");
    const start = main.getByRole("link", { name: "Start planning" });
    const example = main.getByRole("link", { name: "See example trip" });
    await expect(start).toHaveAttribute("href", "/plan");
    await expect(example).toHaveAttribute("href", "/trips/new-orleans-example");
    for (const link of [start, example]) {
      const box = await link.boundingBox();
      expect(box?.width).toBeGreaterThanOrEqual(44);
      expect(box?.height).toBeGreaterThanOrEqual(44);
    }
  });
});
