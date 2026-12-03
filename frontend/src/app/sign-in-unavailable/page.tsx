import type { Metadata } from "next";

export const metadata: Metadata = { robots: { index: false } };

export default function SignInUnavailable(): React.ReactElement {
  return <h1>Sign-in is not configured</h1>;
}
