/** Service-wise spend chart (Recharts horizontal bar chart over services). */

import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import type { ServiceSpend } from '../../types/api';
import { formatUsd } from '../../utils/format';

interface ServiceBreakdownChartProps {
  services: ServiceSpend[];
}

export function ServiceBreakdownChart({ services }: ServiceBreakdownChartProps) {
  return (
    <figure aria-label="Service spend breakdown chart" className="h-72">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart
          data={services}
          layout="vertical"
          margin={{ top: 8, right: 16, bottom: 0, left: 8 }}
        >
          <CartesianGrid stroke="#334155" strokeDasharray="3 3" horizontal={false} />
          <XAxis
            type="number"
            tickFormatter={(value: number) => formatUsd(value)}
            tick={{ fill: '#94a3b8', fontSize: 12 }}
          />
          <YAxis
            type="category"
            dataKey="service"
            width={72}
            tick={{ fill: '#94a3b8', fontSize: 12 }}
          />
          <Tooltip
            formatter={(value: number | string) => formatUsd(Number(value))}
            contentStyle={{ background: '#1e293b', border: '1px solid #334155', borderRadius: 8 }}
            labelStyle={{ color: '#94a3b8' }}
          />
          <Bar dataKey="spend_usd" fill="#3b82f6" barSize={20} radius={[0, 4, 4, 0]} />
        </BarChart>
      </ResponsiveContainer>
    </figure>
  );
}
