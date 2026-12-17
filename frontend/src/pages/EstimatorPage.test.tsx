/** Tests for the Estimator page: modes, forms, validation, API integration, results. */

import { render, screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter } from 'react-router-dom';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import * as estimatorApi from '../api/estimator';
import type {
  ArchitectureOptions,
  ComparisonResponse,
  EstimateResponse,
} from '../types/api';
import { EstimatorPage } from './EstimatorPage';

vi.mock('../api/estimator', () => ({
  getArchitectures: vi.fn(),
  postEstimate: vi.fn(),
  postCompare: vi.fn(),
}));

const architectures: ArchitectureOptions = {
  currency: 'USD',
  region: 'ap-south-1',
  options: {
    ec2: {
      instance_types: ['t3.medium', 'm5.large'],
      storage_per_gb_month_usd: 0.0928,
      data_transfer_out_per_gb_usd: 0.1093,
      input_fields: ['instance_type'],
    },
    lambda: {
      memory_options: [
        { memory_mb: 512, memory_gb: 0.5 },
        { memory_mb: 1024, memory_gb: 1 },
      ],
      compute_per_gb_second_usd: 0.0000166667,
      requests_per_million_usd: 0.2,
      input_fields: ['memory_mb'],
    },
    s3: {
      storage_classes: [
        { class_id: 'standard', storage_class: 'S3 Standard', storage_per_gb_month_usd: 0.025 },
        { class_id: 'glacier_deep_archive', storage_class: 'S3 Glacier Deep Archive', storage_per_gb_month_usd: 0.002 },
      ],
      input_fields: ['storage_class'],
    },
    rds: {
      instance_classes: ['db.t3.medium', 'db.m5.large'],
      storage_per_gb_month_usd: 0.138,
      input_fields: ['instance_class'],
    },
  },
  pricing_sources: ['ec2_pricing v1.0.0 — illustrative demo values'],
  disclaimer: 'Prices are illustrative demo values for portfolio use only; not official AWS prices.',
};

const estimateResponse: EstimateResponse = {
  kind: 'ec2',
  name: 'EC2 t3.medium × 2',
  label: 'EC2 t3.medium × 2',
  monthly_recurring_usd: 82.49,
  annual_recurring_usd: 989.87,
  one_time_usd: 0,
  first_year_total_usd: 989.87,
  cost_breakdown: [
    { item: 'Compute', monthly_usd: 67.74, annual_usd: 812.88, detail: '0.0464 USD/hour × 2 instance(s) × 730.0 running hours/month' },
    { item: 'Storage (EBS gp3)', monthly_usd: 9.28, annual_usd: 111.36, detail: '100.0 GB total provisioned × 0.0928 USD/GB-month' },
  ],
  assumptions: ['On-demand pricing; illustrative demo values for ap-south-1.'],
  currency: 'USD',
  region: 'ap-south-1',
  pricing_sources: ['ec2_pricing v1.0.0 — illustrative demo values'],
  disclaimer: 'Prices are illustrative demo values for portfolio use only; not official AWS prices.',
};

function comparisonResponse(overrides?: Partial<ComparisonResponse>): ComparisonResponse {
  return {
    baseline_name: 'EC2 baseline',
    target_name: 'Lambda target',
    alternatives: [
      { name: 'EC2 baseline', kind: 'ec2', monthly_recurring_usd: 33.87, annual_recurring_usd: 406.46, one_time_usd: 0, first_year_total_usd: 406.46 },
      { name: 'Lambda target', kind: 'lambda', monthly_recurring_usd: 1.87, annual_recurring_usd: 22.4, one_time_usd: 0, first_year_total_usd: 22.4 },
    ],
    monthly_difference_usd: -32.01,
    percent_difference: -94.49,
    lower_cost_alternative: 'Lambda target',
    monthly_savings_usd: 32.01,
    annual_savings_usd: 384.06,
    migration_one_time_usd: 500,
    target_first_year_with_migration_usd: 522.4,
    break_even_months: 15.62,
    break_even_status: 'achieves_savings',
    break_even_note: 'Break-even = migration cost (500.0 USD) ÷ monthly savings (32.01 USD).',
    currency: 'USD',
    region: 'ap-south-1',
    pricing_sources: [
      'ec2_pricing v1.0.0 — illustrative demo values',
      'lambda_pricing v1.0.0 — illustrative demo values',
    ],
    disclaimer: 'Prices are illustrative demo values for portfolio use only; not official AWS prices.',
    ...overrides,
  };
}

const getArchitectures = vi.mocked(estimatorApi.getArchitectures);
const postEstimate = vi.mocked(estimatorApi.postEstimate);
const postCompare = vi.mocked(estimatorApi.postCompare);

function renderPage() {
  return render(
    <MemoryRouter initialEntries={['/estimator']}>
      <EstimatorPage />
    </MemoryRouter>,
  );
}

async function fillValidEc2Draft(user: ReturnType<typeof userEvent.setup>) {
  await user.selectOptions(screen.getByLabelText(/Instance type/), 't3.medium');
}

async function switchKind(user: ReturnType<typeof userEvent.setup>, label: string, idPrefix: string) {
  await user.click(screen.getByLabelText(label));
  void idPrefix;
}

describe('EstimatorPage', () => {
  beforeEach(() => {
    getArchitectures.mockReset();
    postEstimate.mockReset();
    postCompare.mockReset();
    getArchitectures.mockResolvedValue(architectures);
    postEstimate.mockResolvedValue(estimateResponse);
    postCompare.mockResolvedValue(comparisonResponse());
  });

  it('shows a loading state while architecture options load', () => {
    getArchitectures.mockReturnValue(new Promise(() => undefined));
    renderPage();
    expect(screen.getByRole('status', { name: 'Loading' })).toBeInTheDocument();
  });

  it('renders both estimator modes and the service options once loaded', async () => {
    renderPage();
    expect(await screen.findByRole('tab', { name: 'Individual estimate' })).toBeInTheDocument();
    expect(screen.getByRole('tab', { name: 'Compare alternatives' })).toBeInTheDocument();
    expect(screen.getByLabelText('Amazon EC2')).toBeInTheDocument();
    expect(screen.getByLabelText('AWS Lambda')).toBeInTheDocument();
    expect(screen.getByLabelText('Amazon S3')).toBeInTheDocument();
    expect(screen.getByLabelText('Amazon RDS')).toBeInTheDocument();
  });

  it('switches modes and back without losing the estimate form', async () => {
    const user = userEvent.setup();
    renderPage();
    await screen.findByRole('tab', { name: 'Individual estimate' });

    await user.click(screen.getByRole('tab', { name: 'Compare alternatives' }));
    expect(screen.getByText('Baseline')).toBeInTheDocument();
    expect(screen.getByText('Proposed alternative')).toBeInTheDocument();
    expect(screen.getByLabelText('Migration cost (USD, one-time)')).toBeInTheDocument();

    await user.click(screen.getByRole('tab', { name: 'Individual estimate' }));
    expect(screen.getByRole('button', { name: 'Calculate estimate' })).toBeInTheDocument();
    expect(screen.queryByText('Proposed alternative')).not.toBeInTheDocument();
  });

  it('renders per-kind fields and catalog-backed selects when the service changes', async () => {
    const user = userEvent.setup();
    renderPage();
    await screen.findByRole('tab', { name: 'Individual estimate' });

    await fillValidEc2Draft(user);
    expect(screen.getByLabelText('Instance type')).toHaveValue('t3.medium');

    await switchKind(user, 'AWS Lambda', 'estimate');
    expect(screen.getByLabelText('Monthly invocations')).toBeInTheDocument();
    expect(screen.getByLabelText('Average execution duration (ms)')).toBeInTheDocument();
    expect(screen.queryByLabelText('Instance type')).not.toBeInTheDocument();

    await user.selectOptions(screen.getByLabelText('Memory configuration'), '512');
    expect(screen.getByLabelText('Memory configuration')).toHaveValue('512');

    await switchKind(user, 'Amazon S3', 'estimate');
    expect(screen.getByLabelText('Storage class')).toBeInTheDocument();
    const classSelect = screen.getByLabelText('Storage class') as HTMLSelectElement;
    expect([...classSelect.options].map((o) => o.textContent)).toEqual(
      expect.arrayContaining(['S3 Standard', 'S3 Glacier Deep Archive']),
    );

    await switchKind(user, 'Amazon RDS', 'estimate');
    expect(screen.getByLabelText('Database instance class')).toBeInTheDocument();
    expect(screen.queryByLabelText('Storage class')).not.toBeInTheDocument();
  });

  it('validates EC2 inputs inline and only submits a valid request', async () => {
    const user = userEvent.setup();
    renderPage();
    await screen.findByRole('tab', { name: 'Individual estimate' });

    await user.click(screen.getByRole('button', { name: 'Calculate estimate' }));
    expect(screen.getByText('Select a supported instance type.')).toBeInTheDocument();
    expect(postEstimate).not.toHaveBeenCalled();

    await fillValidEc2Draft(user);
    await user.clear(screen.getByLabelText('Monthly running hours'));
    await user.type(screen.getByLabelText('Monthly running hours'), '800');
    await user.click(screen.getByRole('button', { name: 'Calculate estimate' }));
    expect(screen.getByText(/at most 744/)).toBeInTheDocument();
    expect(postEstimate).not.toHaveBeenCalled();

    await user.clear(screen.getByLabelText('Monthly running hours'));
    await user.type(screen.getByLabelText('Monthly running hours'), '730');
    await user.clear(screen.getByLabelText('Storage (GB)'));
    await user.type(screen.getByLabelText('Storage (GB)'), '100');
    await user.clear(screen.getByLabelText('Data transfer out (GB)'));
    await user.type(screen.getByLabelText('Data transfer out (GB)'), '50');
    await user.click(screen.getByRole('button', { name: 'Calculate estimate' }));

    expect(postEstimate).toHaveBeenCalledTimes(1);
    expect(postEstimate.mock.calls[0][0]).toEqual({
      name: undefined,
      extra_monthly_usd: 0,
      extra_one_time_usd: 0,
      kind: 'ec2',
      instance_type: 't3.medium',
      monthly_running_hours: 730,
      instance_count: 1,
      storage_gb: 100,
      data_transfer_out_gb: 50,
    });
  });

  it('validates Lambda duration and invocation boundaries', async () => {
    const user = userEvent.setup();
    renderPage();
    await screen.findByRole('tab', { name: 'Individual estimate' });

    await switchKind(user, 'AWS Lambda', 'estimate');
    await user.selectOptions(screen.getByLabelText('Memory configuration'), '512');
    await user.clear(screen.getByLabelText('Average execution duration (ms)'));
    await user.type(screen.getByLabelText('Average execution duration (ms)'), '1000000');
    await user.click(screen.getByRole('button', { name: 'Calculate estimate' }));
    expect(screen.getByText(/at most 900000 ms/)).toBeInTheDocument();
    expect(postEstimate).not.toHaveBeenCalled();

    await user.clear(screen.getByLabelText('Average execution duration (ms)'));
    await user.type(screen.getByLabelText('Average execution duration (ms)'), '200');
    await user.clear(screen.getByLabelText('Monthly invocations'));
    await user.type(screen.getByLabelText('Monthly invocations'), '10000000001');
    await user.click(screen.getByRole('button', { name: 'Calculate estimate' }));
    expect(screen.getByText(/up to 10,000,000,000/)).toBeInTheDocument();
    expect(postEstimate).not.toHaveBeenCalled();
  }, 20000);

  it('validates S3 storage boundary', async () => {
    const user = userEvent.setup();
    renderPage();
    await screen.findByRole('tab', { name: 'Individual estimate' });

    await switchKind(user, 'Amazon S3', 'estimate');
    await user.selectOptions(screen.getByLabelText('Storage class'), 'standard');
    await user.clear(screen.getByLabelText('Storage volume (GB)'));
    await user.type(screen.getByLabelText('Storage volume (GB)'), '-5');
    await user.click(screen.getByRole('button', { name: 'Calculate estimate' }));
    expect(screen.getByText(/zero or greater/)).toBeInTheDocument();
    expect(postEstimate).not.toHaveBeenCalled();
  }, 20000);

  it('validates RDS hours boundary', async () => {
    const user = userEvent.setup();
    renderPage();
    await screen.findByRole('tab', { name: 'Individual estimate' });

    await switchKind(user, 'Amazon RDS', 'estimate');
    await user.selectOptions(screen.getByLabelText('Database instance class'), 'db.t3.medium');
    await user.clear(screen.getByLabelText('Monthly running hours'));
    await user.type(screen.getByLabelText('Monthly running hours'), '0');
    await user.click(screen.getByRole('button', { name: 'Calculate estimate' }));
    expect(screen.getAllByText(/greater than 0/).length).toBeGreaterThan(0);
    expect(postEstimate).not.toHaveBeenCalled();
  }, 20000);

  it('renders backend estimate results, breakdown, and pricing context', async () => {
    const user = userEvent.setup();
    renderPage();
    await screen.findByRole('tab', { name: 'Individual estimate' });

    await fillValidEc2Draft(user);
    await user.click(screen.getByRole('button', { name: 'Calculate estimate' }));

    expect(await screen.findByText('$82.49')).toBeInTheDocument();
    expect(screen.getAllByText('$989.87').length).toBeGreaterThan(0);
    expect(screen.getByText('Monthly recurring cost')).toBeInTheDocument();
    expect(screen.getByText('Annual recurring cost')).toBeInTheDocument();
    expect(screen.getByText('One-time cost')).toBeInTheDocument();
    expect(screen.getByText('First-year total')).toBeInTheDocument();
    expect(screen.getByText('Compute')).toBeInTheDocument();
    expect(screen.getByText('Storage (EBS gp3)')).toBeInTheDocument();
    expect(screen.getByText('0.0464 USD/hour × 2 instance(s) × 730.0 running hours/month')).toBeInTheDocument();
    expect(screen.getAllByText(/not official AWS prices/).length).toBeGreaterThan(0);
    expect(screen.getByText(/Region ap-south-1/)).toBeInTheDocument();
  });

  it('flags stale results after editing the configuration', async () => {
    const user = userEvent.setup();
    renderPage();
    await screen.findByRole('tab', { name: 'Individual estimate' });

    await fillValidEc2Draft(user);
    await user.click(screen.getByRole('button', { name: 'Calculate estimate' }));
    expect(await screen.findByText('$82.49')).toBeInTheDocument();

    await user.clear(screen.getByLabelText('Instance count'));
    await user.type(screen.getByLabelText('Instance count'), '2');
    expect(screen.getByText(/recalculate to refresh/i)).toBeInTheDocument();
    expect(screen.getByText('$82.49')).toBeInTheDocument();
  });

  it('shows estimate API errors with a retry that resubmits', async () => {
    const user = userEvent.setup();
    postEstimate
      .mockRejectedValueOnce(
        new Error("Unsupported EC2 instance type 'c6g.2xlarge'. Supported types: m5.large, t3.medium."),
      )
      .mockResolvedValueOnce(estimateResponse);
    renderPage();
    await screen.findByRole('tab', { name: 'Individual estimate' });

    await fillValidEc2Draft(user);
    await user.click(screen.getByRole('button', { name: 'Calculate estimate' }));
    expect(await screen.findByRole('alert')).toBeInTheDocument();
    expect(screen.getByText(/Unsupported EC2 instance type/)).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'Retry' }));
    expect(await screen.findByText('$82.49')).toBeInTheDocument();
    expect(postEstimate).toHaveBeenCalledTimes(2);
  });

  it('keeps comparison alternatives independent and submits both configurations', async () => {
    const user = userEvent.setup();
    renderPage();
    await screen.findByRole('tab', { name: 'Individual estimate' });
    await user.click(screen.getByRole('tab', { name: 'Compare alternatives' }));

    const baseline = screen.getByLabelText('Baseline configuration');
    const target = screen.getByLabelText('Proposed alternative configuration');

    expect(within(baseline).getByLabelText('Instance type')).toBeInTheDocument();
    expect(within(target).queryByLabelText('Instance type')).not.toBeInTheDocument();

    await user.click(within(target).getByLabelText('AWS Lambda'));
    await user.selectOptions(within(target).getByLabelText('Memory configuration'), '512');
    await user.selectOptions(within(baseline).getByLabelText('Instance type'), 't3.medium');
    await user.clear(screen.getByLabelText('Migration cost (USD, one-time)'));
    await user.type(screen.getByLabelText('Migration cost (USD, one-time)'), '500');
    await user.click(screen.getByRole('button', { name: 'Compare alternatives' }));

    expect(postCompare).toHaveBeenCalledTimes(1);
    const request = postCompare.mock.calls[0][0];
    expect(request.alternatives).toHaveLength(2);
    expect(request.alternatives[0].kind).toBe('ec2');
    expect(request.alternatives[1].kind).toBe('lambda');
    expect(request.migration_one_time_usd).toBe(500);
  });

  async function submitValidComparison() {
    const user = userEvent.setup();
    renderPage();
    await screen.findByRole('tab', { name: 'Individual estimate' });
    await user.click(screen.getByRole('tab', { name: 'Compare alternatives' }));

    const baseline = screen.getByLabelText('Baseline configuration');
    const target = screen.getByLabelText('Proposed alternative configuration');
    await user.selectOptions(within(baseline).getByLabelText('Instance type'), 't3.medium');
    await user.click(within(target).getByLabelText('AWS Lambda'));
    await user.selectOptions(within(target).getByLabelText('Memory configuration'), '512');
    await user.click(screen.getByRole('button', { name: 'Compare alternatives' }));
  }

  it('renders positive savings with a break-even period', async () => {
    await submitValidComparison();
    expect(await screen.findByText('15.62 months')).toBeInTheDocument();
    expect(screen.getByText('Monthly savings')).toBeInTheDocument();
    expect(screen.getByText('$32.01')).toBeInTheDocument();
    expect(screen.getByText('Annual savings')).toBeInTheDocument();
    expect(screen.getByText('$384.06')).toBeInTheDocument();
    expect(screen.getByText(/saves \$32\.01 per month/)).toBeInTheDocument();
    expect(screen.getByText('EC2 baseline')).toBeInTheDocument();
    expect(screen.getByText('Lambda target')).toBeInTheDocument();
    expect(screen.getByText('Lower-cost alternative')).toBeInTheDocument();
    expect(screen.getByText(/Migration cost \(one-time\)/)).toBeInTheDocument();
  });

  it('renders negative savings without a fabricated break-even value', async () => {
    postCompare.mockResolvedValue(
      comparisonResponse({
        monthly_difference_usd: 32.01,
        percent_difference: 94.49,
        lower_cost_alternative: 'EC2 baseline',
        monthly_savings_usd: -32.01,
        annual_savings_usd: -384.06,
        break_even_months: null,
        break_even_status: 'no_recurring_savings',
        break_even_note: 'The target alternative increases the recurring monthly cost; break-even is not applicable.',
      }),
    );
    await submitValidComparison();

    expect(await screen.findByText('Not applicable')).toBeInTheDocument();
    expect(screen.getByText(/costs \$32\.01 more per month/)).toBeInTheDocument();
    expect(screen.getByText(/increases the recurring monthly cost/)).toBeInTheDocument();
    expect(screen.getByText('-$32.01')).toBeInTheDocument();
  });

  it('renders zero savings with the backend explanation', async () => {
    postCompare.mockResolvedValue(
      comparisonResponse({
        monthly_difference_usd: 0,
        percent_difference: 0,
        monthly_savings_usd: 0,
        annual_savings_usd: 0,
        break_even_months: null,
        break_even_status: 'no_recurring_savings',
        break_even_note: 'The alternatives have identical recurring monthly costs; break-even is not applicable.',
      }),
    );
    await submitValidComparison();

    expect(await screen.findByText('Not applicable')).toBeInTheDocument();
    expect(screen.getAllByText(/identical recurring monthly costs/).length).toBeGreaterThan(0);
    expect(screen.queryByText('Lower-cost alternative')).not.toBeInTheDocument();
  });

  it('validates migration cost inline and blocks submission when negative', async () => {
    const user = userEvent.setup();
    renderPage();
    await screen.findByRole('tab', { name: 'Individual estimate' });
    await user.click(screen.getByRole('tab', { name: 'Compare alternatives' }));

    const baseline = screen.getByLabelText('Baseline configuration');
    const target = screen.getByLabelText('Proposed alternative configuration');
    await user.selectOptions(within(baseline).getByLabelText('Instance type'), 't3.medium');
    await user.click(within(target).getByLabelText('AWS Lambda'));
    await user.selectOptions(within(target).getByLabelText('Memory configuration'), '512');

    const migrationInput = screen.getByLabelText('Migration cost (USD, one-time)');
    await user.clear(migrationInput);
    await user.type(migrationInput, '-50');
    await user.click(screen.getByRole('button', { name: 'Compare alternatives' }));

    expect(screen.getByText('Migration cost must be a valid number zero or greater.')).toBeInTheDocument();
    expect(migrationInput).toHaveAttribute('aria-invalid', 'true');
    expect(postCompare).not.toHaveBeenCalled();

    await user.clear(migrationInput);
    await user.type(migrationInput, '250');
    expect(screen.queryByText('Migration cost must be a valid number zero or greater.')).not.toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: 'Compare alternatives' }));
    expect(postCompare).toHaveBeenCalledTimes(1);
  });

  it('shows an error with retry when architecture options fail to load', async () => {
    const user = userEvent.setup();
    getArchitectures
      .mockRejectedValueOnce(new Error('Could not reach the CloudPilot API. Is the backend running?'))
      .mockResolvedValueOnce(architectures);
    renderPage();
    expect(await screen.findByRole('alert')).toBeInTheDocument();
    expect(screen.getByText(/Could not reach the CloudPilot API/)).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'Retry' }));
    expect(await screen.findByRole('tab', { name: 'Individual estimate' })).toBeInTheDocument();
    expect(getArchitectures).toHaveBeenCalledTimes(2);
  });
});
