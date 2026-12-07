import { useEffect, useState } from "react";

const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api/v1";

/**
 * Subscribe to Backend SSE /api/v1/events/stream for real-time Admin alerts.
 * Automatically reconnects on network drops and exposes the latest incoming alert.
 */
export function useAlertStream({ onAlertCreated, onAlertUpdated } = {}) {
  const [connected, setConnected] = useState(false);
  const [latestAlert, setLatestAlert] = useState(null);

  useEffect(() => {
    const token = localStorage.getItem("access_token");
    if (!token) {
      setConnected(false);
      return undefined;
    }

    const url = `${API_BASE}/events/stream?token=${encodeURIComponent(token)}`;
    const eventSource = new EventSource(url);

    eventSource.addEventListener("connected", () => {
      setConnected(true);
    });

    eventSource.addEventListener("alert_created", (event) => {
      try {
        const alert = JSON.parse(event.data);
        setLatestAlert(alert);
        if (onAlertCreated) onAlertCreated(alert);
      } catch {
        // Ignore malformed frame
      }
    });

    eventSource.addEventListener("alert_updated", (event) => {
      try {
        const alert = JSON.parse(event.data);
        if (onAlertUpdated) onAlertUpdated(alert);
      } catch {
        // Ignore malformed frame
      }
    });

    eventSource.onerror = () => {
      setConnected(false);
    };

    return () => {
      eventSource.close();
      setConnected(false);
    };
  }, [onAlertCreated, onAlertUpdated]);

  return { connected, latestAlert, dismissLatestAlert: () => setLatestAlert(null) };
}
