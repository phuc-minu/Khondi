const usd = new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 });

export function formatUsd(amount: number): string {
  return usd.format(amount);
}

const usdWithCents = new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" });

export function formatUsdCents(cents: number): string {
  return cents % 100 === 0 ? formatUsd(cents / 100) : usdWithCents.format(cents / 100);
}

export function sumUsd(amounts: readonly number[]): number {
  return amounts.reduce((total, amount) => total + amount, 0);
}
