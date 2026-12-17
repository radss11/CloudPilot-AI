/**
 * Generic data-fetching hook shared by all pages.
 *
 * Usage: const summary = useApi(getSummary);
 * Pages pass stable module-level fetchers (not inline closures), so the effect can
 * key on the retry counter alone.
 */

import { useCallback, useEffect, useState } from 'react';

export interface ApiState<T> {
  data: T | null;
  loading: boolean;
  error: string | null;
  retry: () => void;
}

export function useApi<T>(fetcher: () => Promise<T>): ApiState<T> {
  const [data, setData] = useState<T | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);
  const [attempt, setAttempt] = useState<number>(0);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setError(null);
    fetcher()
      .then((result) => {
        if (!cancelled) {
          setData(result);
          setLoading(false);
        }
      })
      .catch((cause: unknown) => {
        if (!cancelled) {
          setError(cause instanceof Error ? cause.message : 'Unexpected error.');
          setLoading(false);
        }
      });
    return () => {
      cancelled = true;
    };
    // fetcher is a stable module-level function by convention; retry re-runs the effect.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [attempt]);

  const retry = useCallback(() => setAttempt((current) => current + 1), []);

  return { data, loading, error, retry };
}
