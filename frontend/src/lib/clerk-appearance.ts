import type { ClerkProvider } from "@clerk/nextjs";
import type { ComponentProps } from "react";

export const clerkAppearance = {
  variables: { colorPrimary: "#0F5F5C", colorPrimaryForeground: "#FFFFFF" },
  options: { logoImageUrl: "/phrundi.svg", logoPlacement: "inside" },
} satisfies ComponentProps<typeof ClerkProvider>["appearance"];
