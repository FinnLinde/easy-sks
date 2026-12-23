import { useCallback, useEffect, useState } from "react";

type Settled<T> = {
  load: () => Promise<T>;
  attempt: number;
  data: T | null;
  failed: boolean;
};

/** Runs a stable `load` function on mount and whenever it changes; stale responses are dropped. */
export function useAsyncData<T>(load: () => Promise<T>) {
  const [attempt, setAttempt] = useState(0);
  const [settled, setSettled] = useState<Settled<T> | null>(null);

  useEffect(() => {
    let active = true;
    load().then(
      (data) => {
        if (active) setSettled({ load, attempt, data, failed: false });
      },
      () => {
        if (active) setSettled({ load, attempt, data: null, failed: true });
      }
    );
    return () => {
      active = false;
    };
  }, [load, attempt]);

  const reload = useCallback(() => setAttempt((current) => current + 1), []);
  const latest = settled?.load === load ? settled : null;
  const loading = latest?.attempt !== attempt;

  return {
    data: latest?.data ?? null,
    loading,
    failed: !loading && Boolean(latest?.failed),
    reload,
  };
}
