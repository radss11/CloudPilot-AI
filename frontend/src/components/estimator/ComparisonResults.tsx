/** Side-by-side alternative cards plus savings, migration, and break-even summary. */

import type { ComparisonResponse } from '../../types/api';
import { formatSignedPercent, formatUsd } from '../../utils/format';
import { MetricCard } from '../common/MetricCard';
import { PricingDisclaimer } from './PricingDisclaimer';

interface ComparisonResultsProps {
  result: ComparisonResponse;
}

function AlternativeCard({
  name,
  kind,
  monthly,
  annual,
  oneTime,
  firstYear,
  highlighted,
}: {
  name: string;
  kind: string;
  monthly: number;
  annual: number;
  oneTime: number;
  firstYear: number;
  highlighted: boolean;
}) {
  return (
    <article
      className={`rounded-lg border p-4 ${
        highlighted ? 'border-green-500/60 bg-slate-800' : 'border-slate-700 bg-slate-800'
      }`}
    >
      <div className="flex items-center justify-between gap-2">
        <h3 className="text-base font-semibold text-slate-100">{name}</h3>
        <span className="rounded-full bg-blue-500/15 px-2 py-0.5 text-xs font-medium text-blue-300">
          {kind}
        </span>
      </div>
      {highlighted && <p className="mt-1 text-xs font-medium text-green-400">Lower-cost alternative</p>}
      <dl className="mt-3 space-y-1 text-sm text-slate-300">
        <div className="flex justify-between gap-4">
          <dt>Monthly recurring</dt>
          <dd className="text-slate-100">{formatUsd(monthly)}</dd>
        </div>
        <div className="flex justify-between gap-4">
          <dt>Annual recurring</dt>
          <dd className="text-slate-100">{formatUsd(annual)}</dd>
        </div>
        <div className="flex justify-between gap-4">
          <dt>One-time</dt>
          <dd className="text-slate-100">{formatUsd(oneTime)}</dd>
        </div>
        <div className="flex justify-between gap-4">
          <dt>First-year total</dt>
          <dd className="text-slate-100">{formatUsd(firstYear)}</dd>
        </div>
      </dl>
    </article>
  );
}

export function ComparisonResults({ result }: ComparisonResultsProps) {
  const [baseline, target] = result.alternatives;
  const saves = result.monthly_savings_usd > 0;
  const costs = result.monthly_savings_usd < 0;
  const hasCostDifference = saves || costs;

  return (
    <section className="space-y-4" aria-label="Comparison results">
      <div className="grid gap-4 lg:grid-cols-2">
        <AlternativeCard
          name={baseline.name}
          kind={baseline.kind}
          monthly={baseline.monthly_recurring_usd}
          annual={baseline.annual_recurring_usd}
          oneTime={baseline.one_time_usd}
          firstYear={baseline.first_year_total_usd}
          highlighted={hasCostDifference && result.lower_cost_alternative === baseline.name}
        />
        <AlternativeCard
          name={target.name}
          kind={target.kind}
          monthly={target.monthly_recurring_usd}
          annual={target.annual_recurring_usd}
          oneTime={target.one_time_usd}
          firstYear={target.first_year_total_usd}
          highlighted={hasCostDifference && result.lower_cost_alternative === target.name}
        />
      </div>

      <p
        className={
          saves
            ? 'text-sm font-medium text-green-400'
            : costs
              ? 'text-sm font-medium text-red-400'
              : 'text-sm font-medium text-slate-300'
        }
      >
        {saves &&
          `The proposed alternative saves ${formatUsd(result.monthly_savings_usd)} per month.`}
        {costs &&
          `The proposed alternative costs ${formatUsd(Math.abs(result.monthly_savings_usd))} more per month.`}
        {!saves && !costs && 'The alternatives have identical recurring monthly costs.'}
      </p>

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <MetricCard
          label="Monthly difference"
          value={formatUsd(result.monthly_difference_usd)}
          sublabel={result.percent_difference == null ? undefined : `${formatSignedPercent(result.percent_difference)} vs baseline`}
        />
        <MetricCard
          label="Monthly savings"
          value={formatUsd(result.monthly_savings_usd)}
          sublabel="Baseline minus proposed; negative means higher cost."
        />
        <MetricCard label="Annual savings" value={formatUsd(result.annual_savings_usd)} />
        <MetricCard
          label="Migration cost (one-time)"
          value={formatUsd(result.migration_one_time_usd)}
          sublabel="Never merged into recurring savings."
        />
      </div>

      <section className="rounded-lg border border-slate-700 bg-slate-800 p-4">
        <h3 className="text-sm font-semibold uppercase tracking-wide text-slate-400">
          Break-even
        </h3>
        <p className="mt-2 text-2xl font-semibold text-slate-100">
          {result.break_even_months == null
            ? 'Not applicable'
            : result.break_even_months === 0
              ? 'Immediate'
              : `${result.break_even_months} months`}
        </p>
        <p className="mt-2 text-sm text-slate-300">
          Proposed first-year total including migration:{' '}
          <span className="font-medium text-slate-100">
            {formatUsd(result.target_first_year_with_migration_usd)}
          </span>
        </p>
        <p className="mt-2 text-xs text-slate-400">{result.break_even_note}</p>
      </section>

      <PricingDisclaimer
        currency={result.currency}
        region={result.region}
        pricingSources={result.pricing_sources}
        disclaimer={result.disclaimer}
      />
    </section>
  );
}
