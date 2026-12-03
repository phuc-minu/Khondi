const allowedPaths = ["/home", "/budget"] as const;

export function safeRedirect(value: string | null): (typeof allowedPaths)[number] {
  return allowedPaths.find((path) => path === value) ?? "/home";
}
