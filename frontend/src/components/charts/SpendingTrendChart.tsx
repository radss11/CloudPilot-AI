/** Daily spending trend chart (Recharts area chart over daily_totals). */

import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import type { DailyTotal } from '../../types/api';
import { formatDateLabel, formatUsd } from '../../utils/format';

interface SpendingTrendChartProps {
  dailyTotals: DailyTotal[];
}

export function SpendingTrendChart({ dailyTotals }: SpendingTrendChartProps) {
  return (
    <figure aria-label="Spending trend chart" className="h-72">
      <ResponsiveContainer width="100%" height="100%">
        <AreaChart data={dailyTotals} margin={{ top: 8, right: 12, bottom: 0, left: 8 }}>
          <defs>
            <linearGradient id="spendFill" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="#3b82f6" stopOpacity={0.35} />
              <stop offset="100%" stopColor="#3b82f6" stopOpacity={0.03} />
            </linearGradient>
          </defs>
          <CartesianGrid stroke="#334155" strokeDasharray="3 3" vertical={false} />
          <XAxis
            dataKey="date"
            tickFormatter={formatDateLabel}
            minTickGap={28}
            tick={{ fill: '#94a3b8', fontSize: 12 }}
          />
          <YAxis
            tickFormatter={(value: number) => formatUsd(value)}
            width={72}
            tick={{ fill: '#94a3b8', fontSize: 12 }}
          />
          <Tooltip
            labelFormatter={(label: string) => formatDateLabel(label)}
            formatter={(value: number | string) => formatUsd(Number(value))}
            contentStyle={{ background: '#1e293b', border: '1px solid #334155', borderRadius: 8 }}
            labelStyle={{ color: '#94a3b8' }}
          />
          <Area
            type="monotone"
            dataKey="amount_usd"
            stroke="#3b82f6"
            strokeWidth={2}
            fill="url(#spendFill)"
          />
        </AreaChart>
      </ResponsiveContainer>
    </figure>
  );
}
