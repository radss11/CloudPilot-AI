/** Card rendering one optimization recommendation with its action steps. */

import type { Recommendation } from '../../types/api';
import { formatUsd } from '../../utils/format';

interface RecommendationCardProps {
  recommendation: Recommendation;
}

export function RecommendationCard({ recommendation }: RecommendationCardProps) {
  const savingsLabel =
    recommendation.savings_type === 'monthly'
      ? `Estimated savings (monthly): ${formatUsd(recommendation.estimated_savings_usd)}`
      : `Excess spend (one-time): ${formatUsd(recommendation.estimated_savings_usd)}`;

  return (
    <article className="rounded-lg border border-slate-700 bg-slate-800 p-4">
      <h3 className="text-base font-semibold text-slate-100">{recommendation.title}</h3>
      <p className="mt-2 text-sm text-slate-300">{recommendation.description}</p>
      <p className="mt-3 text-sm font-medium text-green-400">{savingsLabel}</p>
      <h4 className="mt-4 text-xs font-semibold uppercase tracking-wide text-slate-400">
        Recommended actions
      </h4>
      <ol className="mt-2 list-decimal space-y-1 pl-5 text-sm text-slate-300">
        {recommendation.action_steps.map((step) => (
          <li key={step}>{step}</li>
        ))}
      </ol>
      <h4 className="mt-4 text-xs font-semibold uppercase tracking-wide text-slate-400">
        Calculation basis
      </h4>
      <pre className="mt-2 overflow-x-auto rounded-md border border-slate-700 bg-slate-900 p-2 text-xs text-slate-300">
        {recommendation.calculation_basis}
      </pre>
    </article>
  );
}
