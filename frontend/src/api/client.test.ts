/** Tests for the API client: envelope unwrapping and error handling. */

import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { ApiError, apiGet } from './client';

type FetchMock = ReturnType<typeof vi.fn>;

const okResponse = (body: unknown) => ({
  ok: true,
  status: 200,
  json: async () => body,
});

const errorResponse = (body: unknown, status = 422) => ({
  ok: false,
  status,
  json: async () => body,
});

describe('apiGet', () => {
  let fetchMock: FetchMock;

  beforeEach(() => {
    fetchMock = vi.fn();
    vi.stubGlobal('fetch', fetchMock);
  });

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it('returns the unwrapped data payload on a successful envelope', async () => {
    fetchMock.mockResolvedValueOnce(
      okResponse({
        success: true,
        data: { months_returned: 3 },
        metadata: { data_source: 'synthetic', request_id: 'r1', timestamp: 't' },
      }),
    );
    await expect(apiGet<{ months_returned: number }>('/dashboard/spending-history')).resolves.toEqual({
      months_returned: 3,
    });
  });

  it('appends serialized query parameters to the request URL', async () => {
    fetchMock.mockResolvedValueOnce(okResponse({ success: true, data: {}, metadata: {} }));
    await apiGet('/optimizer/findings', { finding_type: 'spike', min_savings_usd: 5 });
    const calledUrl = String(fetchMock.mock.calls[0][0]);
    expect(calledUrl).toContain('/optimizer/findings?');
    expect(calledUrl).toContain('finding_type=spike');
    expect(calledUrl).toContain('min_savings_usd=5');
  });

  it('throws ApiError with the backend message when success is false', async () => {
    fetchMock.mockResolvedValue(
      errorResponse({
        success: false,
        error: { code: 'VALIDATION_ERROR', message: 'Request validation failed.' },
        metadata: {},
      }),
    );
    await expect(apiGet('/optimizer/findings')).rejects.toBeInstanceOf(ApiError);
    await expect(apiGet('/optimizer/findings')).rejects.toThrow('Request validation failed.');
  });

  it('throws ApiError with a friendly message when the network call fails', async () => {
    fetchMock.mockRejectedValueOnce(new TypeError('fetch failed'));
    await expect(apiGet('/dashboard/summary')).rejects.toThrow(
      'Could not reach the CloudPilot API. Is the backend running?',
    );
  });
});
