const allowedPaths: readonly "/home"[] = ["/home"];

export function safeRedirect(value: string | null): "/home" {
  return allowedPaths.find((path) => path === value) ?? "/home";
}
