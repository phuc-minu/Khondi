import { ClerkProvider } from "@clerk/nextjs";
import { clerkAppearance } from "../../lib/clerk-appearance";
import type { Metadata } from "next";
import { BudgetPlanner } from "../../components/BudgetPlanner";

export const dynamic = "force-dynamic";
export const metadata: Metadata = { title: "Get an AI trip estimate" };

export default function BudgetPage(): React.ReactElement {
  // The Core 3 server provider forwards this client option to preserve the open form on session loss.
  const clientOptions = { __internal_invokeMiddlewareOnAuthStateChange: false };
  return (
    <ClerkProvider
      publishableKey={process.env.CLERK_PUBLISHABLE_KEY}
      appearance={clerkAppearance}
      signInUrl="/login"
      afterSignOutUrl="/login"
      {...clientOptions}
    >
      <BudgetPlanner useAnywhere={process.env.ESTIMATE_PROVIDER !== "anthropic"} />
    </ClerkProvider>
  );
}
