/** Card rendering one optimization finding (underutilized resource or cost spike). */

import type { Finding } from '../../types/api';
import { formatUsd } from '../../utils/format';

interface FindingCardProps {
  finding: Finding;
}

function TypeBadge({ findingType }: { findingType: Finding['finding_type'] }) {
  const styles =
    findingType === 'underutilized'
      ? 'bg-blue-500/15 text-blue-300'
      : 'bg-red-500/15 text-red-300';
  const label = findingType === 'underutilized' ? 'Underutilized' : 'Spending spike';
  return (
    <span className={`rounded-full px-2 py-0.5 text-xs font-medium ${styles}`}>{label}</span>
  );
}

export function FindingCard({ finding }: FindingCardProps) {
  const savingsLabel =
    finding.savings_type === 'monthly'
      ? `Estimated savings (monthly): ${formatUsd(finding.estimated_savings_usd)}`
      : `Excess spend (one-time): ${formatUsd(finding.estimated_savings_usd)}`;

  return (
    <article className="rounded-lg border border-slate-700 bg-slate-800 p-4">
      <div className="flex items-center gap-3">
        <TypeBadge findingType={finding.finding_type} />
        <h3 className="text-base font-semibold text-slate-100">{findingHeader(finding)}</h3>
      </div>
      <div className="mt-3 space-y-1 text-sm text-slate-300">{findingDetails(finding)}</div>
      <p className="mt-3 text-sm font-medium text-green-400">{savingsLabel}</p>
      <p className="mt-2 text-xs text-slate-500">{finding.evidence.formula}</p>
    </article>
  );
}

function findingHeader(finding: Finding): string {
  if (finding.finding_type === 'underutilized') {
    return finding.resource_name ?? finding.resource_id;
  }
  const dates = finding.evidence.days.map((day) => day.date).join(', ');
  return `${finding.service ?? 'unknown service'} spike — ${dates}`;
}

function findingDetails(finding: Finding) {
  if (finding.finding_type === 'underutilized') {
    const evidence = finding.evidence;
    return (
      <>
        <p>
          {finding.resource_type} · {finding.service} · {finding.region}
        </p>
        <p>
          Average CPU {evidence.avg_cpu_percent}% over {evidence.sample_days} days
          (threshold {evidence.threshold_percent}%).
        </p>
      </>
    );
  }
  return finding.evidence.days.map((day) => (
    <p key={day.date}>
      {day.date}: expected {formatUsd(day.expected_usd)}, actual {formatUsd(day.actual_usd)}{' '}
      (z-score {day.z_score}).
    </p>
  ));
}
