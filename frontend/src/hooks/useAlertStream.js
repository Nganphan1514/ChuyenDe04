import { useEffect, useRef, useState } from "react";

import { useAuth } from "../context/AuthContext";
import { api, API_BASE } from "../services/api";

/**
 * Subscribe to Backend SSE /api/v1/events/stream for real-time Admin alerts.
 * Automatically reconnects on network drops and exposes the latest incoming alert.
 */
export function useAlertStream({ onAlertCreated, onAlertUpdated } = {}) {
  const [connected, setConnected] = useState(false);
  const [latestAlert, setLatestAlert] = useState(null);
  const { accessToken } = useAuth();

  const handlers = useRef(null);

  useEffect(() => {
    handlers.current = { onAlertCreated, onAlertUpdated };
  }, [onAlertCreated, onAlertUpdated]);

  useEffect(() => {
    if (!accessToken) {
      setConnected(false);
      return undefined;
    }

    const url = `${API_BASE}/events/stream?token=${encodeURIComponent(accessToken)}`;
    const eventSource = new EventSource(url);

    eventSource.addEventListener("connected", () => {
      setConnected(true);
    });

    eventSource.addEventListener("alert_created", (event) => {
      try {
        const alert = JSON.parse(event.data);
        setLatestAlert(alert);
        handlers.current?.onAlertCreated?.(alert);
      } catch {
        // Ignore malformed frame
      }
    });

    eventSource.addEventListener("alert_updated", (event) => {
      try {
        const alert = JSON.parse(event.data);
        handlers.current?.onAlertUpdated?.(alert);
      } catch {
        // Ignore malformed frame
      }
    });

    eventSource.onerror = () => {
      setConnected(false);
      if (eventSource.readyState === EventSource.CLOSED) {
        // EventSource cannot retry an HTTP 401 with a new token on its own.
        api.get("/auth/me").catch(() => {});
      }
    };

    return () => {
      eventSource.close();
      setConnected(false);
    };
  }, [accessToken]);

  return { connected, latestAlert, dismissLatestAlert: () => setLatestAlert(null) };
}
