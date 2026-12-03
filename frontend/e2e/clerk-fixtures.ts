import { clerk, setupClerkTestingToken } from "@clerk/testing/playwright";
import { expect, test as base, type Page } from "@playwright/test";
import { requireClerkKeys, testEmail } from "./clerk.setup";

export async function completeEmailCodeSignIn(page: Page): Promise<void> {
  await page.getByLabel("Email address").fill(testEmail);
  // Clerk can render the code input before the verification code is ready.
  const [prepared] = await Promise.all([
    page.waitForResponse((response) =>
      response.request().method() === "POST" && new URL(response.url()).pathname.endsWith("/prepare_first_factor"),
    ),
    page.getByRole("button", { name: "Continue", exact: true }).click(),
  ]);
  expect(prepared.ok()).toBe(true);
  const code = page.getByRole("textbox", { name: "Enter verification code" });
  await expect(code).toBeVisible();
  await expect(code).toBeEnabled();
  await code.pressSequentially("424242");
}

export const configuredTest = base.extend({
  page: async ({ page }, use) => {
    requireClerkKeys();
    await setupClerkTestingToken({ page });
    await use(page);
  },
});

export const signedInTest = configuredTest.extend({
  page: async ({ page }, use) => {
    await page.goto("/login");
    await clerk.signIn({ page, signInParams: { strategy: "email_code", identifier: testEmail } });
    await page.goto("/home");
    await expect(page).toHaveURL("/home");
    await use(page);
  },
});
