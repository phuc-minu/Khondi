export type NavItem = { href: string; label: string };
export const mainNavigation: readonly NavItem[] = [
  { href: "/home", label: "Home" },
  { href: "/trips/new-orleans-example", label: "Example trip" },
  { href: "/about#how-it-works", label: "How it works" },
  { href: "/about", label: "About" },
];
