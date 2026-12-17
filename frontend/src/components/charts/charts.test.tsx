/** Smoke tests: both chart components mount with sample data without crashing. */

import { render } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import { ServiceBreakdownChart } from './ServiceBreakdownChart';
import { SpendingTrendChart } from './SpendingTrendChart';

const dailyTotals = [
  { date: '2024-08-19', amount_usd: 4.83 },
  { date: '2024-08-20', amount_usd: 4.85 },
  { date: '2024-08-21', amount_usd: 4.87 },
];

const services = [
  { service: 'ec2', spend_usd: 168.39, percent_of_total: 37.0, change_vs_previous_month_percent: -8.12 },
  { service: 'rds', spend_usd: 135.21, percent_of_total: 29.7, change_vs_previous_month_percent: 1.4 },
];

describe('chart components', () => {
  it('renders the spending trend chart container', () => {
    const { container } = render(<SpendingTrendChart dailyTotals={dailyTotals} />);
    const figure = container.querySelector('figure[aria-label="Spending trend chart"]');
    expect(figure).not.toBeNull();
  });

  it('renders the service breakdown chart container', () => {
    const { container } = render(<ServiceBreakdownChart services={services} />);
    const figure = container.querySelector(
      'figure[aria-label="Service spend breakdown chart"]',
    );
    expect(figure).not.toBeNull();
  });
});
