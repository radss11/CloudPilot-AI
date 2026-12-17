/** Tests for the Optimization page: loading, populated, and error states. */

import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import type { FindingsResponse, RecommendationsResponse } from '../types/api';
import * as optimizerApi from '../api/optimizer';
import { OptimizationPage } from './OptimizationPage';

vi.mock('../api/optimizer', () => ({
  getFindings: vi.fn(),
  getRecommendations: vi.fn(),
}));

const findings: FindingsResponse = {
  finding_count: 2,
  total_monthly_savings_usd: 16.7,
  total_one_time_savings_usd: 9.98,
  findings: [
    {
      finding_id: 'find_underutil_res_ec2_web_staging',
      finding_type: 'underutilized',
      resource_id: 'res_ec2_web_staging',
      resource_name: 'web-server-staging',
      service: 'ec2',
      resource_type: 't3.medium',
      region: 'ap-south-1',
      savings_type: 'monthly',
      estimated_savings_usd: 16.7,
      detected_at: '2024-09-28',
      evidence: {
        avg_cpu_percent: 6.1,
        sample_days: 90,
        threshold_percent: 10.0,
        lookback_days: 7,
        formula: 'estimated_monthly_savings = monthly_cost_usd × DOWNSIZE_SAVINGS_FACTOR (0.5)',
      },
    },
    {
      finding_id: 'find_spike_ec2_2024-08-19',
      finding_type: 'spike',
      resource_id: null,
      resource_name: null,
      service: 'ec2',
      resource_type: null,
      region: null,
      savings_type: 'one_time',
      estimated_savings_usd: 9.98,
      detected_at: '2024-09-28',
      evidence: {
        days: [
          {
            date: '2024-08-19',
            expected_usd: 2.27,
            actual_usd: 5.71,
            deviation_usd: 3.44,
            z_score: 3.3,
          },
        ],
        window_days: 30,
        stddev_multiplier: 2.0,
        formula: 'one_time_excess = Σ(daily_actual_usd − rolling_mean_usd)',
      },
    },
  ],
};

const recommendations: RecommendationsResponse = {
  recommendation_count: 1,
  total_monthly_savings_usd: 16.7,
  total_one_time_savings_usd: 0.0,
  recommendations: [
    {
      recommendation_id: 'rec_001',
      title: 'Downsize underutilized ec2 resource web-server-staging',
      description: 'Average CPU utilization is 6.1% (threshold 10.0%).',
      finding_id: 'find_underutil_res_ec2_web_staging',
      finding_type: 'underutilized',
      resource_id: 'res_ec2_web_staging',
      service: 'ec2',
      savings_type: 'monthly',
      estimated_savings_usd: 16.7,
      evidence: { avg_cpu_percent: 6.1 },
      action_steps: ['Confirm no scheduled jobs run on this resource.'],
      calculation_basis: 'estimated_monthly_savings = monthly_cost_usd × DOWNSIZE_SAVINGS_FACTOR (0.5)',
    },
  ],
};

function renderPage() {
  return render(
    <MemoryRouter initialEntries={['/optimization']}>
      <OptimizationPage />
    </MemoryRouter>,
  );
}

const getFindings = vi.mocked(optimizerApi.getFindings);
const getRecommendations = vi.mocked(optimizerApi.getRecommendations);

describe('OptimizationPage', () => {
  beforeEach(() => {
    getFindings.mockReset();
    getRecommendations.mockReset();
    getFindings.mockResolvedValue(findings);
    getRecommendations.mockResolvedValue(recommendations);
  });

  it('shows a loading state while requests are pending', () => {
    getFindings.mockReturnValue(new Promise(() => undefined));
    getRecommendations.mockReturnValue(new Promise(() => undefined));
    renderPage();
    // Both sections render their own spinner while loading.
    expect(screen.getAllByRole('status', { name: 'Loading' }).length).toBeGreaterThan(0);
  });

  it('renders both finding types with distinct savings labels', async () => {
    renderPage();
    expect(await screen.findByText('web-server-staging')).toBeInTheDocument();
    expect(screen.getByText('Underutilized')).toBeInTheDocument();
    expect(screen.getByText(/ec2 spike — 2024-08-19/)).toBeInTheDocument();
    expect(screen.getByText('Spending spike')).toBeInTheDocument();
    // The monthly-savings label appears on both the finding card and the
    // recommendation card, so assert on all matches rather than a single one.
    const monthlyLabels = screen.getAllByText(/Estimated savings \(monthly\): \$16\.70/);
    expect(monthlyLabels.length).toBeGreaterThan(0);
    // The one-time label appears only on the spike finding card.
    expect(screen.getByText(/Excess spend \(one-time\): \$9\.98/)).toBeInTheDocument();
  });

  it('renders recommendation content and action steps', async () => {
    renderPage();
    expect(
      await screen.findByText('Downsize underutilized ec2 resource web-server-staging'),
    ).toBeInTheDocument();
    expect(
      screen.getByText('Confirm no scheduled jobs run on this resource.'),
    ).toBeInTheDocument();
  });

  it('renders retry controls when a request fails', async () => {
    getFindings.mockRejectedValue(new Error('Could not reach the CloudPilot API.'));
    renderPage();
    // Only the findings request fails here; the recommendations request still
    // succeeds, so exactly one alert with a retry button is expected.
    expect(await screen.findAllByRole('alert')).toHaveLength(1);
    expect(screen.getAllByRole('button', { name: 'Retry' }).length).toBeGreaterThan(0);
    expect(
      await screen.findByText('Downsize underutilized ec2 resource web-server-staging'),
    ).toBeInTheDocument();
  });
});
