"use client";

import { useState, useEffect, useCallback, DependencyList } from "react";

/**
 * Format a number as Indian Rupee string (e.g. 89999 → "89,999").
 */
export function formatPrice(n: number): string {
  return n.toLocaleString("en-IN");
}

/**
 * Generic async-load hook.
 *
 * Usage:
 *   const { data, loading, reload } = useAsyncLoad(() => fetchCart());
 */
export function useAsyncLoad<T>(
  fetchFn: () => Promise<T>,
  deps: DependencyList = []
) {
  const [data, setData] = useState<T | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<Error | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const result = await fetchFn();
      setData(result);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err : new Error(String(err)));
    } finally {
      setLoading(false);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, deps);

  useEffect(() => {
    load();
  }, [load]);

  return { data, loading, error, reload: load };
}
