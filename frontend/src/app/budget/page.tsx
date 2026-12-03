import { ClerkProvider } from "@clerk/nextjs";
import type { Metadata } from "next";
import { BudgetPlanner } from "../../components/BudgetPlanner";

export const dynamic = "force-dynamic";
export const metadata: Metadata = { title: "Get an AI trip estimate" };

export default function BudgetPage(): React.ReactElement {
  // Clerk 6.39.9 forwards this client option from the server provider.
  // Keep token renewal active without refreshing away the open form on session loss.
  const clientOptions = { __unstable_invokeMiddlewareOnAuthStateChange: false };
  return (
    <ClerkProvider
      publishableKey={process.env.CLERK_PUBLISHABLE_KEY}
      signInUrl="/login"
      afterSignOutUrl="/login"
      {...clientOptions}
    >
      <BudgetPlanner />
    </ClerkProvider>
  );
}
