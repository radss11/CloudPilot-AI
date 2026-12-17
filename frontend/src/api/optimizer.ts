/** API calls for the optimizer endpoints (GET /api/v1/optimizer/*). */

import { apiGet } from './client';
import type { FindingsResponse, RecommendationsResponse } from '../types/api';

export interface FindingsParams {
  finding_type?: 'all' | 'underutilized' | 'spike';
  min_savings_usd?: number;
}

export function getFindings(params: FindingsParams = {}): Promise<FindingsResponse> {
  return apiGet<FindingsResponse>('/optimizer/findings', {
    finding_type: params.finding_type,
    min_savings_usd: params.min_savings_usd,
  });
}

export function getRecommendations(limit?: number): Promise<RecommendationsResponse> {
  return apiGet<RecommendationsResponse>('/optimizer/recommendations', { limit });
}
