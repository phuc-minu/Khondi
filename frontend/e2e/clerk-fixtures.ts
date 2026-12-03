import { clerk, setupClerkTestingToken } from "@clerk/testing/playwright";
import { expect, test as base } from "@playwright/test";
import { requireClerkKeys, testEmail } from "./clerk.setup";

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
