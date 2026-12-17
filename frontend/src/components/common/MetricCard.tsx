/** Card displaying one headline metric with an optional delta indicator. */

interface MetricCardProps {
  label: string;
  value: string;
  sublabel?: string;
  /** Delta text plus whether it is favourable (green) or unfavourable (red). */
  delta?: { text: string; favourable: boolean } | null;
}

export function MetricCard({ label, value, sublabel, delta }: MetricCardProps) {
  return (
    <article className="rounded-lg border border-slate-700 bg-slate-800 p-4">
      <p className="text-xs font-medium uppercase tracking-wide text-slate-400">{label}</p>
      <p className="mt-2 text-2xl font-semibold text-slate-100">{value}</p>
      {delta && (
        <p className={delta.favourable ? 'mt-1 text-sm text-green-400' : 'mt-1 text-sm text-red-400'}>
          {delta.text}
        </p>
      )}
      {sublabel && <p className="mt-1 text-sm text-slate-400">{sublabel}</p>}
    </article>
  );
}
