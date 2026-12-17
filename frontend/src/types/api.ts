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

// ── Estimator payloads (T3.1 backend, consumed in T3.2) ───────────────────────

export type EstimatorKind = 'ec2' | 'lambda' | 's3' | 'rds';

export interface EstimatorInputBase {
  name?: string;
  extra_monthly_usd: number;
  extra_one_time_usd: number;
}

export interface Ec2EstimateInput extends EstimatorInputBase {
  kind: 'ec2';
  instance_type: string;
  monthly_running_hours: number;
  instance_count: number;
  storage_gb: number;
  data_transfer_out_gb: number;
}

export interface LambdaEstimateInput extends EstimatorInputBase {
  kind: 'lambda';
  monthly_invocations: number;
  memory_mb: number;
  average_duration_ms: number;
}

export interface S3EstimateInput extends EstimatorInputBase {
  kind: 's3';
  storage_class: string;
  storage_gb: number;
}

export interface RdsEstimateInput extends EstimatorInputBase {
  kind: 'rds';
  instance_class: string;
  monthly_running_hours: number;
  instance_count: number;
  storage_gb: number;
}

export type EstimateRequest =
  | Ec2EstimateInput
  | LambdaEstimateInput
  | S3EstimateInput
  | RdsEstimateInput;

export interface CostBreakdownItem {
  item: string;
  monthly_usd: number;
  annual_usd: number;
  detail: string;
}

export interface EstimateResponse {
  kind: EstimatorKind;
  name: string;
  label: string;
  monthly_recurring_usd: number;
  annual_recurring_usd: number;
  one_time_usd: number;
  first_year_total_usd: number;
  cost_breakdown: CostBreakdownItem[];
  assumptions: string[];
  currency: string;
  region: string;
  pricing_sources: string[];
  disclaimer: string;
}

export interface Ec2ArchitectureOption {
  instance_types: string[];
  storage_per_gb_month_usd: number;
  data_transfer_out_per_gb_usd: number;
  input_fields: string[];
}

export interface LambdaMemoryOption {
  memory_mb: number;
  memory_gb: number;
}

export interface LambdaArchitectureOption {
  memory_options: LambdaMemoryOption[];
  compute_per_gb_second_usd: number;
  requests_per_million_usd: number;
  input_fields: string[];
}

export interface S3StorageClassOption {
  class_id: string;
  storage_class: string;
  storage_per_gb_month_usd: number;
}

export interface S3ArchitectureOption {
  storage_classes: S3StorageClassOption[];
  input_fields: string[];
}

export interface RdsArchitectureOption {
  instance_classes: string[];
  storage_per_gb_month_usd: number;
  input_fields: string[];
}

export interface ArchitectureOptions {
  currency: string;
  region: string;
  options: {
    ec2: Ec2ArchitectureOption;
    lambda: LambdaArchitectureOption;
    s3: S3ArchitectureOption;
    rds: RdsArchitectureOption;
  };
  pricing_sources: string[];
  disclaimer: string;
}

export interface ComparisonAlternativeSummary {
  name: string;
  kind: EstimatorKind;
  monthly_recurring_usd: number;
  annual_recurring_usd: number;
  one_time_usd: number;
  first_year_total_usd: number;
}

export interface ComparisonResponse {
  baseline_name: string;
  target_name: string;
  alternatives: ComparisonAlternativeSummary[];
  monthly_difference_usd: number;
  percent_difference: number | null;
  lower_cost_alternative: string;
  monthly_savings_usd: number;
  annual_savings_usd: number;
  migration_one_time_usd: number;
  target_first_year_with_migration_usd: number;
  break_even_months: number | null;
  break_even_status: 'achieves_savings' | 'no_recurring_savings';
  break_even_note: string;
  currency: string;
  region: string;
  pricing_sources: string[];
  disclaimer: string;
}

export interface CompareRequest {
  alternatives: EstimateRequest[];
  migration_one_time_usd: number;
}

export interface RecommendationsResponse {
  recommendation_count: number;
  total_monthly_savings_usd: number;
  total_one_time_savings_usd: number;
  recommendations: Recommendation[];
}
