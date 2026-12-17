/** Tests for the RecommendationCard component. */

import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import { RecommendationCard } from './RecommendationCard';
import type { Recommendation } from '../../types/api';

const recommendation: Recommendation = {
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
  action_steps: [
    'Confirm no scheduled jobs run on this resource.',
    'Snapshot or back up the resource.',
    'Downsize the instance one size lower.',
    'Monitor CPU utilization for a week.',
  ],
  calculation_basis: 'estimated_monthly_savings = monthly_cost_usd × DOWNSIZE_SAVINGS_FACTOR (0.5)',
};

describe('RecommendationCard', () => {
  it('renders title, monthly savings label, and calculation basis', () => {
    render(<RecommendationCard recommendation={recommendation} />);
    expect(
      screen.getByText('Downsize underutilized ec2 resource web-server-staging'),
    ).toBeInTheDocument();
    expect(screen.getByText(/Estimated savings \(monthly\): \$16\.70/)).toBeInTheDocument();
    expect(
      screen.getByText(/DOWNSIZE_SAVINGS_FACTOR/),
    ).toBeInTheDocument();
  });

  it('renders every action step as a list item', () => {
    render(<RecommendationCard recommendation={recommendation} />);
    for (const step of recommendation.action_steps) {
      expect(screen.getByText(step)).toBeInTheDocument();
    }
  });

  it('labels one-time savings distinctly for spike recommendations', () => {
    render(
      <RecommendationCard
        recommendation={{ ...recommendation, savings_type: 'one_time', estimated_savings_usd: 9.98 }}
      />,
    );
    expect(screen.getByText(/Excess spend \(one-time\): \$9\.98/)).toBeInTheDocument();
  });
});
