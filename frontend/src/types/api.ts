/** TypeScript types for the CloudPilot AI backend API payloads. */

/** Successful response envelope returned by every backend endpoint. */
export interface ApiEnvelope<T> {
  success: boolean;
  data: T;
  metadata: {
    data_source: string;
    request_id: string;
    timestamp: string;
  };
}

// ── Dashboard payloads ────────────────────────────────────────────────────────

export interface MonthTotal {
  month: string;
  total_spend_usd: number;
}

export interface DailyTotal {
  date: string;
  amount_usd: number;
}

export interface CurrentMonthSummary {
  month: string;
  total_spend_usd: number;
  change_usd: number | null;
  change_percent: number | null;
}

export interface FindingsSummary {
  underutilized_count: number;
  spike_count: number;
  total_monthly_savings_usd: number;
  total_one_time_savings_usd: number;
}

export interface DashboardSummary {
  current_month: CurrentMonthSummary;
  previous_month: MonthTotal;
  comparison_day_window: number;
  comparison_basis: string;
  findings_summary: FindingsSummary;
}

export interface SpendingHistory {
  months_returned: number;
  months: MonthTotal[];
  daily_totals: DailyTotal[];
}

export interface ServiceSpend {
  service: string;
  spend_usd: number;
  percent_of_total: number;
  change_vs_previous_month_percent: number | null;
}

export interface ServiceBreakdown {
  month: string;
  day_window: number;
  total_spend_usd: number;
  services: ServiceSpend[];
}

// ── Optimizer payloads ────────────────────────────────────────────────────────

export interface UnderutilizedEvidence {
  avg_cpu_percent: number;
  sample_days: number;
  threshold_percent: number;
  lookback_days: number;
  formula: string;
}

export interface SpikeDay {
  date: string;
  expected_usd: number;
  actual_usd: number;
  deviation_usd: number;
  z_score: number;
}

export interface SpikeEvidence {
  days: SpikeDay[];
  window_days: number;
  stddev_multiplier: number;
  formula: string;
}

export interface UnderutilizedFinding {
  finding_id: string;
  finding_type: 'underutilized';
  resource_id: string;
  resource_name: string | null;
  service: string | null;
  resource_type: string | null;
  region: string | null;
  savings_type: 'monthly';
  estimated_savings_usd: number;
  detected_at: string | null;
  evidence: UnderutilizedEvidence;
}

export interface SpikeFinding {
  finding_id: string;
  finding_type: 'spike';
  resource_id: null;
  resource_name: string | null;
  service: string | null;
  resource_type: string | null;
  region: string | null;
  savings_type: 'one_time';
  estimated_savings_usd: number;
  detected_at: string | null;
  evidence: SpikeEvidence;
}

/** Discriminated union — narrow with `finding.finding_type`. */
export type Finding = UnderutilizedFinding | SpikeFinding;

export interface FindingsResponse {
  finding_count: number;
  total_monthly_savings_usd: number;
  total_one_time_savings_usd: number;
  findings: Finding[];
}

export interface Recommendation {
  recommendation_id: string;
  title: string;
  description: string;
  finding_id: string;
  finding_type: 'underutilized' | 'spike';
  resource_id: string | null;
  service: string | null;
  savings_type: 'monthly' | 'one_time';
  estimated_savings_usd: number;
  evidence: Record<string, unknown>;
  action_steps: string[];
  calculation_basis: string;
}

export interface RecommendationsResponse {
  recommendation_count: number;
  total_monthly_savings_usd: number;
  total_one_time_savings_usd: number;
  recommendations: Recommendation[];
}
