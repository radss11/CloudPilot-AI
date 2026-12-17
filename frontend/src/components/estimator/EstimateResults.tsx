/** Metric cards, breakdown table, and pricing context for a single estimate. */

import type { EstimateResponse } from '../../types/api';
import { formatUsd } from '../../utils/format';
import { MetricCard } from '../common/MetricCard';
import { CostBreakdown } from './CostBreakdown';
import { PricingDisclaimer } from './PricingDisclaimer';

interface EstimateResultsProps {
  result: EstimateResponse;
}

export function EstimateResults({ result }: EstimateResultsProps) {
  return (
    <section className="space-y-4" aria-label="Estimate results">
      <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-400">
        {result.label}
      </h2>
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <MetricCard label="Monthly recurring cost" value={formatUsd(result.monthly_recurring_usd)} />
        <MetricCard label="Annual recurring cost" value={formatUsd(result.annual_recurring_usd)} />
        <MetricCard label="One-time cost" value={formatUsd(result.one_time_usd)} />
        <MetricCard
          label="First-year total"
          value={formatUsd(result.first_year_total_usd)}
          sublabel="Annual recurring plus one-time costs."
        />
      </div>
      <CostBreakdown breakdown={result.cost_breakdown} />
      <PricingDisclaimer
        currency={result.currency}
        region={result.region}
        pricingSources={result.pricing_sources}
        disclaimer={result.disclaimer}
        assumptions={result.assumptions}
      />
    </section>
  );
}
