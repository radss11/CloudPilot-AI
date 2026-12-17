/**
 * Minimal fetch client for the CloudPilot AI backend.
 *
 * Unwraps the standard response envelope ({ success, data, metadata }) and turns
 * failures into ApiError with a user-presentable message. No axios, no interceptors —
 * the backend contract is small and stable.
 */

import type { ApiEnvelope } from '../types/api';

const DEFAULT_BASE_URL = 'http://localhost:8000/api/v1';

const baseUrl: string =
  (import.meta.env.VITE_API_BASE_URL as string | undefined) ?? DEFAULT_BASE_URL;

/** Error thrown for any failed API call; message is safe to show in the UI. */
export class ApiError extends Error {
  constructor(message: string) {
    super(message);
    this.name = 'ApiError';
  }
}

/** Serialize query parameters, skipping undefined values. */
function buildQuery(params?: Record<string, string | number | undefined>): string {
  if (!params) return '';
  const pairs = Object.entries(params)
    .filter(([, value]) => value !== undefined)
    .map(([key, value]) => `${encodeURIComponent(key)}=${encodeURIComponent(String(value))}`);
  return pairs.length > 0 ? `?${pairs.join('&')}` : '';
}

/** Perform a request, unwrap the envelope, and surface failures as ApiError. */
async function request<T>(url: string, init: RequestInit): Promise<T> {
  let response: Response;
  try {
    response = await fetch(url, init);
  } catch {
    throw new ApiError('Could not reach the CloudPilot API. Is the backend running?');
  }

  let body: (ApiEnvelope<T> & { error?: { message?: string } }) | null = null;
  try {
    body = (await response.json()) as ApiEnvelope<T> & { error?: { message?: string } };
  } catch {
    // Non-JSON body — handled by the failure branch below.
  }

  if (!response.ok || !body || body.success !== true) {
    throw new ApiError(
      body?.error?.message ?? `Request failed with status ${response.status}.`,
    );
  }
  return body.data;
}

/** GET a backend endpoint and return the unwrapped `data` payload. */
export async function apiGet<T>(
  path: string,
  params?: Record<string, string | number | undefined>,
): Promise<T> {
  return request<T>(`${baseUrl}${path}${buildQuery(params)}`, { method: 'GET' });
}

/** POST a JSON body to a backend endpoint and return the unwrapped `data` payload. */
export async function apiPost<T>(path: string, body: unknown): Promise<T> {
  return request<T>(`${baseUrl}${path}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });
}
