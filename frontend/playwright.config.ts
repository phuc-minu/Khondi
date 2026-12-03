import { defineConfig, devices } from "@playwright/test";
import { browserBaseUrl, estimateStubUrl } from "./tests/browser-urls";

export default defineConfig({
  testDir: "e2e",
  globalSetup: "./e2e/clerk.setup.ts",
  webServer: [
    { command: "node e2e/budget-api-stub.mjs", port: 4304 },
    {
      command: process.env.E2E_USE_EXISTING_BUILD === "1" ? "npm run start" : "npm run build && npm run start",
      port: 3000,
      reuseExistingServer: !process.env.CI,
      env: { ENVIRONMENT: "ci", API_BASE_URL: estimateStubUrl },
    },
  ],
  use: { baseURL: process.env.BASE_URL ?? browserBaseUrl, trace: "retain-on-failure", screenshot: "only-on-failure" },
  projects: [
    { name: "desktop", use: { ...devices["Desktop Chrome"], viewport: { width: 1280, height: 800 } } },
    { name: "mobile", use: { viewport: { width: 375, height: 812 }, isMobile: true, hasTouch: true } },
  ],
  retries: process.env.CI ? 1 : 0,
  reporter: [["list"], ["html", { open: "never" }]],
});
