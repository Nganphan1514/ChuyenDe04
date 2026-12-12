import { useEffect, useRef, useState } from "react";

import { useAuth } from "../context/AuthContext";
import { api, API_BASE } from "../services/api";

const INITIAL_RETRY_MS = 2000;
const MAX_RETRY_MS = 5000;

/**
 * Parse a single SSE frame block (lines separated by \n) into { event, data }.
 */
function parseSseFrame(rawFrame) {
  let eventName = "message";
  const dataLines = [];

  for (const line of rawFrame.split("\n")) {
    if (!line || line.startsWith(":")) {
      continue;
    }
    if (line.startsWith("event:")) {
      eventName = line.slice(6).trim();
    } else if (line.startsWith("data:")) {
      dataLines.push(line.slice(5).trim());
    }
  }

  return { event: eventName, data: dataLines.join("\n") };
}

/**
 * Subscribe to Backend SSE /api/v1/events/stream for real-time Admin alerts.
 * Uses fetch() streaming with Authorization: Bearer header (never passes JWT in URL).
 * Automatically refreshes on HTTP 401 and reconnects with 2s -> 5s backoff on drops.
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

    let cancelled = false;
    let activeController = null;
    let retryTimer = null;
    let retryDelay = INITIAL_RETRY_MS;

    const dispatchEvent = (eventName, data) => {
      if (eventName === "connected") {
        setConnected(true);
        retryDelay = INITIAL_RETRY_MS;
        return;
      }
      if (!data) {
        return;
      }
      if (eventName === "alert_created") {
        try {
          const alert = JSON.parse(data);
          setLatestAlert(alert);
          handlers.current?.onAlertCreated?.(alert);
        } catch {
          // Ignore malformed frame
        }
      } else if (eventName === "alert_updated") {
        try {
          const alert = JSON.parse(data);
          handlers.current?.onAlertUpdated?.(alert);
        } catch {
          // Ignore malformed frame
        }
      }
    };

    const scheduleReconnect = () => {
      if (cancelled) {
        return;
      }
      const waitMs = retryDelay;
      retryDelay = Math.min(retryDelay * 2, MAX_RETRY_MS);
      retryTimer = setTimeout(() => {
        if (!cancelled) {
          connect();
        }
      }, waitMs);
    };

    const connect = async () => {
      if (cancelled) {
        return;
      }
      activeController = new AbortController();

      try {
        const response = await fetch(`${API_BASE}/events/stream`, {
          method: "GET",
          headers: {
            Authorization: `Bearer ${accessToken}`,
            Accept: "text/event-stream",
          },
          cache: "no-store",
          signal: activeController.signal,
        });

        if (response.status === 401) {
          setConnected(false);
          // Trigger axios interceptor refresh flow; new accessToken re-runs this effect.
          api.get("/auth/me").catch(() => {});
          return;
        }

        if (!response.ok || !response.body) {
          setConnected(false);
          scheduleReconnect();
          return;
        }

        const reader = response.body.getReader();
        const decoder = new TextDecoder("utf-8");
        let buffer = "";

        while (!cancelled) {
          const { value, done } = await reader.read();
          if (done) {
            break;
          }
          buffer += decoder.decode(value, { stream: true }).replace(/\r\n/g, "\n");

          let sepIndex = buffer.indexOf("\n\n");
          while (sepIndex !== -1) {
            const rawFrame = buffer.slice(0, sepIndex);
            buffer = buffer.slice(sepIndex + 2);
            const { event, data } = parseSseFrame(rawFrame);
            dispatchEvent(event, data);
            sepIndex = buffer.indexOf("\n\n");
          }
        }

        if (!cancelled) {
          setConnected(false);
          scheduleReconnect();
        }
      } catch (err) {
        if (cancelled || err?.name === "AbortError") {
          return;
        }
        setConnected(false);
        scheduleReconnect();
      }
    };

    connect();

    return () => {
      cancelled = true;
      if (retryTimer) {
        clearTimeout(retryTimer);
      }
      if (activeController) {
        activeController.abort();
      }
      setConnected(false);
    };
  }, [accessToken]);

  return { connected, latestAlert, dismissLatestAlert: () => setLatestAlert(null) };
}
