import { type ClassValue, clsx } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatCurrency(val?: number): string {
  if (val === undefined || val === null) return "N/A";
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
    maximumFractionDigits: 0
  }).format(val);
}

export function formatPercent(val?: number): string {
  if (val === undefined || val === null) return "N/A";
  return `${val.toFixed(1)}%`;
}
