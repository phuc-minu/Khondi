import { expect, test } from "@playwright/test";

test("account routes fail closed without a session cookie in the site shell @keyless", async ({ page, context }) => {
  for (const path of ["/", "/login", "/login/verify", "/home", "/budget"]) {
    expect((await context.cookies()).some(({ name }) => name.startsWith("__session"))).toBe(false);
    expect((await page.goto(path))?.status(), path).toBe(503);
    await expect(page).toHaveURL(path);
    await expect(page.getByRole("banner")).toBeVisible();
    await expect(page.getByRole("main").getByRole("heading")).toHaveText("Sign-in is not configured");
    await expect(page.getByRole("contentinfo")).toContainText("Khondi uses cookies only to keep you signed in. No analytics.");
  }
});

test("budget API fails closed with JSON @keyless", async ({ request }) => {
  const response = await request.post("/api/budget", { data: "broken" });
  expect(response.status()).toBe(503);
  expect(await response.json()).toMatchObject({ code: "auth_not_configured" });
});
