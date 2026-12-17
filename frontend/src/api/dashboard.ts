/** API calls for the dashboard endpoints (GET /api/v1/dashboard/*). */

import { apiGet } from './client';
import type {
  DashboardSummary,
  ServiceBreakdown,
  SpendingHistory,
} from '../types/api';

export function getSummary(): Promise<DashboardSummary> {
  return apiGet<DashboardSummary>('/dashboard/summary');
}

export function getSpendingHistory(months?: number): Promise<SpendingHistory> {
  return apiGet<SpendingHistory>('/dashboard/spending-history', { months });
}

export function getServiceBreakdown(month?: string): Promise<ServiceBreakdown> {
  return apiGet<ServiceBreakdown>('/dashboard/service-breakdown', { month });
}
