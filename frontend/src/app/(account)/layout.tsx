import { ClerkProvider } from "@clerk/nextjs";
import type { ReactNode } from "react";

export const dynamic = "force-dynamic";

export default function AccountLayout({ children }: { children: ReactNode }): React.ReactElement {
  return (
    <ClerkProvider publishableKey={process.env.CLERK_PUBLISHABLE_KEY} signInUrl="/login" afterSignOutUrl="/login">
      {children}
    </ClerkProvider>
  );
}
