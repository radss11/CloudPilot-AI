/** Optimization page (route `/optimization`): findings and recommendations. */

import { EmptyState } from '../components/common/EmptyState';
import { ErrorState } from '../components/common/ErrorState';
import { LoadingSpinner } from '../components/common/LoadingSpinner';
import { MetricCard } from '../components/common/MetricCard';
import { FindingCard } from '../components/optimizer/FindingCard';
import { RecommendationCard } from '../components/optimizer/RecommendationCard';
import { getFindings, getRecommendations } from '../api/optimizer';
import { useApi } from '../hooks/useApi';
import { formatUsd } from '../utils/format';

export function OptimizationPage() {
  const findings = useApi(getFindings);
  const recommendations = useApi(getRecommendations);

  return (
    <section className="space-y-6">
      <header>
        <h1 className="text-2xl font-semibold">Optimization</h1>
        <p className="mt-1 text-sm text-slate-400">
          Detected inefficiencies and recommended actions. Monthly savings and one-time
          excess spend are reported separately.
        </p>
      </header>

      {/* Savings summary — cards appear once both requests have settled.
          Loading and error states are rendered inside the sections below, once
          per request, so a single failure produces a single alert. */}
      {findings.data && recommendations.data && (
        <div className="grid gap-4 sm:grid-cols-2">
          <MetricCard
            label="Estimated monthly savings"
            value={formatUsd(findings.data.total_monthly_savings_usd)}
            sublabel={`${findings.data.finding_count} finding(s) detected`}
          />
          <MetricCard
            label="One-time excess spend identified"
            value={formatUsd(findings.data.total_one_time_savings_usd)}
            sublabel={`${recommendations.data.recommendation_count} recommendation(s) shown`}
          />
        </div>
      )}

      {/* Findings */}
      <section className="space-y-3">
        <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-400">
          Findings
        </h2>
        {findings.loading && <LoadingSpinner />}
        {findings.error && <ErrorState message={findings.error} onRetry={findings.retry} />}
        {findings.data && findings.data.findings.length === 0 && (
          <EmptyState message="No findings for the current filters." />
        )}
        {findings.data &&
          findings.data.findings.map((finding) => (
            <FindingCard key={finding.finding_id} finding={finding} />
          ))}
      </section>

      {/* Recommendations */}
      <section className="space-y-3">
        <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-400">
          Recommendations
        </h2>
        {recommendations.loading && <LoadingSpinner />}
        {recommendations.error && (
          <ErrorState message={recommendations.error} onRetry={recommendations.retry} />
        )}
        {recommendations.data && recommendations.data.recommendations.length === 0 && (
          <EmptyState message="No recommendations meet the minimum savings threshold." />
        )}
        {recommendations.data &&
          recommendations.data.recommendations.map((recommendation) => (
            <RecommendationCard
              key={recommendation.recommendation_id}
              recommendation={recommendation}
            />
          ))}
      </section>
    </section>
  );
}
