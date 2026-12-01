import { clerkSetup } from "@clerk/testing/playwright";
import { z } from "zod";

export const testEmail = "khondi-e2e+clerk_test@example.com";

export function requireClerkKeys() {
  const { CI, CLERK_PUBLISHABLE_KEY: publishableKey, CLERK_SECRET_KEY: secretKey } = process.env;
  if (!CI || !publishableKey || !secretKey) {
    throw new Error("Clerk browser tests require CI with CLERK_PUBLISHABLE_KEY and CLERK_SECRET_KEY.");
  }
  if (!publishableKey.startsWith("pk_test_") || !secretKey.startsWith("sk_test_")) {
    throw new Error("Clerk browser tests require development instance keys.");
  }
  return { publishableKey, secretKey };
}

export default async function globalSetup() {
  if (!process.env.CI || !process.env.CLERK_PUBLISHABLE_KEY || !process.env.CLERK_SECRET_KEY) return;
  const { publishableKey, secretKey } = requireClerkKeys();
  await clerkSetup({ publishableKey, secretKey, dotenv: false });
  const headers = { Authorization: `Bearer ${secretKey}` };
  const query = new URLSearchParams({ email_address: testEmail });
  const endpoint = "https://api.clerk.com/v1/users";
  const lookup = await fetch(`${endpoint}?${query}`, { headers });
  if (!lookup.ok) throw new Error(`Clerk test user lookup failed (HTTP ${lookup.status}).`);
  const users = z.array(z.object({ id: z.string() })).parse(await lookup.json());
  if (users.length > 0) return;
  const created = await fetch(endpoint, {
    method: "POST",
    headers: { ...headers, "Content-Type": "application/json" },
    body: JSON.stringify({ email_address: [testEmail], skip_password_requirement: true }),
  });
  if (!created.ok) throw new Error(`Clerk test user creation failed (HTTP ${created.status}).`);
  z.object({ id: z.string() }).parse(await created.json());
}
