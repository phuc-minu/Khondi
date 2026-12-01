import { SignIn } from "@clerk/nextjs";
import type { Metadata } from "next";
import { safeRedirect } from "../../../../lib/redirect";
import styles from "./page.module.css";

export const metadata: Metadata = { title: "Sign in" };

export default async function LoginPage({
  searchParams,
}: {
  searchParams: Promise<{ redirect_url?: string | string[] }>;
}): Promise<React.ReactElement> {
  const { redirect_url } = await searchParams;
  const destination = safeRedirect(typeof redirect_url === "string" ? redirect_url : null);
  return (
    <div className={styles.login}>
      <h1 className="visually-hidden">Sign in</h1>
      <SignIn
        routing="path"
        path="/login"
        withSignUp
        forceRedirectUrl={destination}
        signUpForceRedirectUrl={destination}
        appearance={{ elements: { rootBox: styles.card, cardBox: styles.card } }}
      />
    </div>
  );
}
