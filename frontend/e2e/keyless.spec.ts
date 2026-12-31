import { expect, test } from "@playwright/test";

test("account routes fail closed without a session cookie in the site shell @keyless", async ({ page, context }) => {
  for (const path of ["/", "/login", "/login/verify", "/home", "/budget"]) {
    expect((await context.cookies()).some(({ name }) => name.startsWith("__session"))).toBe(false);
    expect((await page.goto(path))?.status(), path).toBe(503);
    await expect(page).toHaveURL(path);
    await expect(page.getByRole("banner")).toBeVisible();
    await expect(page.getByRole("main").getByRole("heading")).toHaveText("Sign-in is not configured");
    await expect(page.getByRole("contentinfo")).toContainText("Phrundi uses cookies only to keep you signed in. No analytics.");
  }
});

for (const path of ["/api/budget", "/api/budget/anywhere", "/api/budget/anywhere/detail"]) {
  test(`${path} fails closed with JSON @keyless`, async ({ request }) => {
    const response = await request.post(path, { data: "broken" });
    expect(response.status()).toBe(503);
    expect(response.headers()["cache-control"]).toBe("no-store");
    await expect(response.json()).resolves.toMatchObject({ code: "auth_not_configured" });
  });
}
