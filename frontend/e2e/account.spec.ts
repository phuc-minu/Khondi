import AxeBuilder from "@axe-core/playwright";
import { expect, type Page } from "@playwright/test";
import { completeEmailCodeSignIn, configuredTest, signedInTest } from "./clerk-fixtures";

const tags = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"];

const signedOutPages = [
  { path: "/login", shows: (page: Page) => page.getByLabel("Email address") },
  // With no sign-in in progress, Clerk shows its invalid-link state at the verify step.
  { path: "/login/verify", shows: (page: Page) => page.getByRole("heading", { name: "This verification link is invalid" }) },
];

for (const { path, shows } of signedOutPages) {
  configuredTest(`opens ${path} without a session cookie`, async ({ page, context }) => {
    expect((await context.cookies()).some(({ name }) => name.startsWith("__session"))).toBe(false);
    const response = await page.goto(path);
    expect(response?.status()).toBe(200);
    expect(new URL(response?.url() ?? page.url()).pathname).toBe(path);
    await expect(shows(page)).toBeVisible();
    await expect(page).toHaveURL(path);
    expect((await context.cookies()).some(({ name }) => name.startsWith("__session"))).toBe(false);
  });
}

configuredTest("redirects signed-out visitors and shows Clerk sign-in", async ({ page }) => {
  await page.goto("/");
  await expect(page).toHaveURL("/login");
  await page.goto("/home");
  await expect(page).toHaveURL("/login?redirect_url=%2Fhome");
  await expect(page.getByLabel("Email address")).toBeVisible();
  for (const provider of ["Google", "Microsoft", "GitHub"]) {
    await expect(page.getByRole("button", { name: new RegExp(provider, "i") })).toBeVisible();
  }
  await expect(page.getByRole("contentinfo")).toContainText("Khondi uses cookies only to keep you signed in. No analytics.");
});

configuredTest("email-code sign-in lands on Home", async ({ page }) => {
  await page.goto("/login?redirect_url=https://evil.example");
  await completeEmailCodeSignIn(page);
  await expect(page).toHaveURL("/home");
});

signedInTest("redirects signed-in visitors to Home, including unsafe destinations", async ({ page }) => {
  for (const path of ["/", "/login", "/login?redirect_url=https://evil.example", "/login?redirect_url=//evil.example"]) {
    await page.goto(path);
    await expect(page).toHaveURL("/home");
  }
});

signedInTest("signs out using the keyboard and protects Home again", async ({ page }) => {
  const signOut = page.getByRole("button", { name: "Sign out" });
  for (let step = 0; step < 35; step++) {
    if (await signOut.evaluate((button) => button === document.activeElement)) break;
    await page.keyboard.press("Tab");
  }
  await expect(signOut).toBeFocused();
  await page.keyboard.press("Enter");
  await expect(page).toHaveURL("/login");
  await page.goto("/home");
  await expect(page).toHaveURL("/login?redirect_url=%2Fhome");
});

for (const width of [320, 375, 768, 1280]) {
  configuredTest(`Login fits and passes axe at ${width}px`, async ({ page }) => {
    await page.setViewportSize({ width, height: 800 });
    await page.goto("/login");
    await expect(page.getByLabel("Email address")).toBeVisible();
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(width);
    expect((await new AxeBuilder({ page }).withTags(tags).analyze()).violations).toEqual([]);
  });

  signedInTest(`Home fits and passes axe at ${width}px`, async ({ page }) => {
    await page.setViewportSize({ width, height: 800 });
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(width);
    expect((await new AxeBuilder({ page }).withTags(tags).analyze()).violations).toEqual([]);
  });
}
