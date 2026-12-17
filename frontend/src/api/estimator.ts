/** API calls for the estimator endpoints (GET/POST /api/v1/estimator/*). */

import { apiGet, apiPost } from './client';
import type {
  ArchitectureOptions,
  CompareRequest,
  ComparisonResponse,
  EstimateRequest,
  EstimateResponse,
} from '../types/api';

export function getArchitectures(): Promise<ArchitectureOptions> {
  return apiGet<ArchitectureOptions>('/estimator/architectures');
}

export function postEstimate(request: EstimateRequest): Promise<EstimateResponse> {
  return apiPost<EstimateResponse>('/estimator/estimate', request);
}

export function postCompare(request: CompareRequest): Promise<ComparisonResponse> {
  return apiPost<ComparisonResponse>('/estimator/compare', request);
}
