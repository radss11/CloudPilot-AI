/** Table of backend-provided cost breakdown items with calculation explanations. */

import type { CostBreakdownItem } from '../../types/api';
import { formatUsd } from '../../utils/format';

interface CostBreakdownProps {
  breakdown: CostBreakdownItem[];
}

export function CostBreakdown({ breakdown }: CostBreakdownProps) {
  return (
    <section className="rounded-lg border border-slate-700 bg-slate-800 p-4">
      <h3 className="mb-3 text-sm font-semibold uppercase tracking-wide text-slate-400">
        Cost breakdown
      </h3>
      <div className="overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead>
            <tr className="border-b border-slate-700 text-xs uppercase tracking-wide text-slate-400">
              <th scope="col" className="py-2 pr-4">Component</th>
              <th scope="col" className="py-2 pr-4">Monthly</th>
              <th scope="col" className="py-2 pr-4">Annual</th>
              <th scope="col" className="py-2">Calculation</th>
            </tr>
          </thead>
          <tbody>
            {breakdown.map((item) => (
              <tr key={item.item} className="border-b border-slate-800 last:border-0">
                <td className="py-2 pr-4 font-medium text-slate-200">{item.item}</td>
                <td className="py-2 pr-4 text-slate-100">{formatUsd(item.monthly_usd)}</td>
                <td className="py-2 pr-4 text-slate-100">{formatUsd(item.annual_usd)}</td>
                <td className="py-2 text-xs text-slate-400">{item.detail}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}
