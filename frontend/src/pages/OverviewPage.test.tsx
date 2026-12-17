/** Tests for the Overview page: loading, populated, and error states. */

import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import type {
  DashboardSummary,
  ServiceBreakdown,
  SpendingHistory,
} from '../types/api';
import * as dashboardApi from '../api/dashboard';
import { OverviewPage } from './OverviewPage';

vi.mock('../api/dashboard', () => ({
  getSummary: vi.fn(),
  getSpendingHistory: vi.fn(),
  getServiceBreakdown: vi.fn(),
}));

const summary: DashboardSummary = {
  current_month: {
    month: '2024-09',
    total_spend_usd: 455.28,
    change_usd: -21.98,
    change_percent: -4.59,
  },
  previous_month: { month: '2024-08', total_spend_usd: 477.26 },
  comparison_day_window: 28,
  comparison_basis: 'previous month summed over the same day-of-month window',
  findings_summary: {
    underutilized_count: 1,
    spike_count: 1,
    total_monthly_savings_usd: 16.7,
    total_one_time_savings_usd: 9.98,
  },
};

const history: SpendingHistory = {
  months_returned: 3,
  months: [{ month: '2024-09', total_spend_usd: 455.28 }],
  daily_totals: [
    { date: '2024-09-27', amount_usd: 4.9 },
    { date: '2024-09-28', amount_usd: 4.9 },
  ],
};

const breakdown: ServiceBreakdown = {
  month: '2024-09',
  day_window: 28,
  total_spend_usd: 455.28,
  services: [
    { service: 'ec2', spend_usd: 168.39, percent_of_total: 37.0, change_vs_previous_month_percent: -8.12 },
  ],
};

function renderPage() {
  return render(
    <MemoryRouter initialEntries={['/']}>
      <OverviewPage />
    </MemoryRouter>,
  );
}

const getSummary = vi.mocked(dashboardApi.getSummary);
const getSpendingHistory = vi.mocked(dashboardApi.getSpendingHistory);
const getServiceBreakdown = vi.mocked(dashboardApi.getServiceBreakdown);

describe('OverviewPage', () => {
  beforeEach(() => {
    getSummary.mockReset();
    getSpendingHistory.mockReset();
    getServiceBreakdown.mockReset();
    getSummary.mockResolvedValue(summary);
    getSpendingHistory.mockResolvedValue(history);
    getServiceBreakdown.mockResolvedValue(breakdown);
  });

  it('shows a loading state while requests are pending', () => {
    getSummary.mockReturnValue(new Promise(() => undefined));
    getSpendingHistory.mockReturnValue(new Promise(() => undefined));
    getServiceBreakdown.mockReturnValue(new Promise(() => undefined));
    renderPage();
    // Multiple sections render their own spinner while loading; at least one
    // loading indicator must be present.
    expect(screen.getAllByRole('status', { name: 'Loading' }).length).toBeGreaterThan(0);
  });

  it('renders summary metrics and both chart sections once data loads', async () => {
    renderPage();
    expect(await screen.findByText('Total spend — 2024-09')).toBeInTheDocument();
    expect(screen.getByText('$455.28')).toBeInTheDocument();
    expect(screen.getByText('-4.59% vs previous month')).toBeInTheDocument();
    expect(screen.getByText('Estimated monthly savings')).toBeInTheDocument();
    expect(screen.getByText('$16.70')).toBeInTheDocument();
    expect(screen.getByText(/One-time excess spend identified/)).toBeInTheDocument();
    expect(screen.getByText('$9.98')).toBeInTheDocument();
    // Await the chart sections too, so all three pending requests settle inside
    // act-wrapped queries and no state update lands after the test ends.
    expect(await screen.findByText('Spending trend (daily)')).toBeInTheDocument();
    expect(await screen.findByText('Spend by service — 2024-09')).toBeInTheDocument();
  });

  it('renders a retry control when the summary request fails', async () => {
    getSummary.mockRejectedValue(new Error('Could not reach the CloudPilot API.'));
    renderPage();
    // The remaining requests still succeed, so chart sections settle too.
    expect(await screen.findAllByRole('alert')).toHaveLength(1);
    expect(screen.getAllByRole('button', { name: 'Retry' }).length).toBeGreaterThan(0);
    expect(await screen.findByText('Spending trend (daily)')).toBeInTheDocument();
    expect(await screen.findByText('Spend by service — 2024-09')).toBeInTheDocument();
  });

  it('links to the optimization page from the header', () => {
    renderPage();
    expect(screen.getByRole('link', { name: /View optimization findings/ })).toHaveAttribute(
      'href',
      '/optimization',
    );
  });
});
