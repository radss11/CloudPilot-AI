/** Overview page (route `/`): spend summary, trend chart, service breakdown. */

import { Link } from 'react-router-dom';
import { ErrorState } from '../components/common/ErrorState';
import { LoadingSpinner } from '../components/common/LoadingSpinner';
import { MetricCard } from '../components/common/MetricCard';
import { ServiceBreakdownChart } from '../components/charts/ServiceBreakdownChart';
import { SpendingTrendChart } from '../components/charts/SpendingTrendChart';
import { getSpendingHistory, getSummary, getServiceBreakdown } from '../api/dashboard';
import { useApi } from '../hooks/useApi';
import { formatSignedPercent, formatUsd } from '../utils/format';

export function OverviewPage() {
  const summary = useApi(getSummary);
  const history = useApi(getSpendingHistory);
  const breakdown = useApi(getServiceBreakdown);

  return (
    <section className="space-y-6">
      <header className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="text-2xl font-semibold">Overview</h1>
        <Link
          to="/optimization"
          className="rounded-md bg-blue-500 px-3 py-1.5 text-sm font-medium text-white hover:bg-blue-600"
        >
          View optimization findings →
        </Link>
      </header>

      {/* Summary metric cards */}
      {summary.loading && <LoadingSpinner />}
      {summary.error && <ErrorState message={summary.error} onRetry={summary.retry} />}
      {summary.data && (
        <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
          <MetricCard
            label={`Total spend — ${summary.data.current_month.month}`}
            value={formatUsd(summary.data.current_month.total_spend_usd)}
            delta={
              summary.data.current_month.change_percent == null
                ? null
                : {
                    text: `${formatSignedPercent(summary.data.current_month.change_percent)} vs previous month`,
                    favourable: summary.data.current_month.change_percent < 0,
                  }
            }
            sublabel={`Previous month (${summary.data.previous_month.month}): ${formatUsd(summary.data.previous_month.total_spend_usd)} over the same ${summary.data.comparison_day_window}-day window`}
          />
          <MetricCard
            label="Estimated monthly savings"
            value={formatUsd(summary.data.findings_summary.total_monthly_savings_usd)}
            sublabel={`${summary.data.findings_summary.underutilized_count} underutilized resource(s)`}
          />
          <MetricCard
            label="One-time excess spend identified"
            value={formatUsd(summary.data.findings_summary.total_one_time_savings_usd)}
            sublabel={`${summary.data.findings_summary.spike_count} spending spike event(s)`}
          />
          <MetricCard
            label="Spend window compared"
            value={`${summary.data.comparison_day_window} days`}
            sublabel={summary.data.comparison_basis}
          />
        </div>
      )}

      {/* Charts */}
      <div className="grid gap-4 xl:grid-cols-3">
        <section className="rounded-lg border border-slate-700 bg-slate-800 p-4 xl:col-span-2">
          <h2 className="mb-3 text-sm font-semibold uppercase tracking-wide text-slate-400">
            Spending trend (daily)
          </h2>
          {history.loading && <LoadingSpinner />}
          {history.error && (
            <ErrorState message={history.error} onRetry={history.retry} />
          )}
          {history.data && <SpendingTrendChart dailyTotals={history.data.daily_totals} />}
        </section>

        <section className="rounded-lg border border-slate-700 bg-slate-800 p-4">
          <h2 className="mb-3 text-sm font-semibold uppercase tracking-wide text-slate-400">
            Spend by service — {breakdown.data?.month ?? ''}
          </h2>
          {breakdown.loading && <LoadingSpinner />}
          {breakdown.error && (
            <ErrorState message={breakdown.error} onRetry={breakdown.retry} />
          )}
          {breakdown.data && (
            <ServiceBreakdownChart services={breakdown.data.services} />
          )}
        </section>
      </div>
    </section>
  );
}
