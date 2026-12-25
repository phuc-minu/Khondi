export function resolveReportSession(owner: string | undefined, clerkSession: string | null | undefined) {
  // An uninitialized Clerk snapshot cannot confirm a change of session.
  if (clerkSession === undefined) return owner;
  if (owner === undefined || clerkSession === owner) return clerkSession;
  return null;
}
