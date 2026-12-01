import { expect, test } from "@playwright/test";

test("account routes fail closed in the site shell @keyless", async ({ page }) => {
  for (const path of ["/", "/login", "/login/verify", "/home"]) {
    expect((await page.goto(path))?.status(), path).toBe(503);
    await expect(page.getByRole("banner")).toBeVisible();
    await expect(page.getByRole("main").getByRole("heading")).toHaveText("Sign-in is not configured");
    await expect(page.getByRole("contentinfo")).toContainText("Khondi uses cookies only to keep you signed in. No analytics.");
  }
});
