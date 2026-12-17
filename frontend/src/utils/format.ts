/** Formatting helpers for currency, percentages, and chart date labels. */

const usdFormatter = new Intl.NumberFormat('en-US', {
  style: 'currency',
  currency: 'USD',
});

/** Format a number as USD; renders an em dash for null/undefined. */
export function formatUsd(value: number | null | undefined): string {
  return value == null ? '—' : usdFormatter.format(value);
}

/** Format a percentage with an explicit + prefix for positive values. */
export function formatSignedPercent(value: number | null | undefined): string {
  return value == null ? '—' : `${value > 0 ? '+' : ''}${value.toFixed(2)}%`;
}

/** Short chart-axis label for an ISO date, e.g. "2024-08-19" → "Aug 19". */
export function formatDateLabel(isoDate: string): string {
  return new Date(isoDate).toLocaleDateString('en-US', {
    month: 'short',
    day: 'numeric',
  });
}
