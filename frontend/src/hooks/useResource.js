import { useEffect, useMemo, useState } from "react";
import { api } from "../services/api";

export function useResource(path, { params, pollMs } = {}) {
  const query = useMemo(() => ({ path, params }), [path, params]);
  const [result, setResult] = useState(null);
  const [revision, setRevision] = useState(0);
  const current = result?.query === query ? result : null;

  useEffect(() => {
    const controller = new AbortController();
    const { signal } = controller;
    let timer;

    async function load() {
      try {
        const { data } = await api.get(query.path, { params: query.params, signal });
        if (!signal.aborted) setResult({ query, data, error: false });
      } catch {
        if (!signal.aborted) {
          setResult((previous) => ({
            query,
            data: previous?.query === query ? previous.data : null,
            error: true,
          }));
        }
      } finally {
        if (!signal.aborted && pollMs) timer = setTimeout(load, pollMs);
      }
    }

    load();
    return () => {
      controller.abort();
      clearTimeout(timer);
    };
  }, [query, revision, pollMs]);

  function reload() {
    setResult((previous) => previous?.query === query ? { ...previous, error: false } : previous);
    setRevision((previous) => previous + 1);
  }

  function setData(update) {
    setResult((previous) => {
      if (previous?.query !== query || previous.data === null) return previous;
      return { ...previous, data: update(previous.data) };
    });
  }

  return { data: current?.data ?? null, error: current?.error ?? false, reload, setData };
}
