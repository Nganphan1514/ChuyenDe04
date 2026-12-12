import { render, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

import { useAlertStream } from "../useAlertStream";

vi.mock("../../context/AuthContext", () => ({
  useAuth: () => ({ accessToken: "test-admin-jwt-token" }),
}));

vi.mock("../../services/api", () => ({
  API_BASE: "/api/v1",
  api: { get: vi.fn(() => Promise.resolve({})) },
}));

function StreamProbe({ onAlertCreated, onAlertUpdated }) {
  const { connected, latestAlert } = useAlertStream({ onAlertCreated, onAlertUpdated });
  return (
    <div>
      <span data-testid="connected">{connected ? "yes" : "no"}</span>
      <span data-testid="latest-id">{latestAlert?.id ?? ""}</span>
    </div>
  );
}

describe("useAlertStream", () => {
  afterEach(() => {
    vi.restoreAllMocks();
  });

  it("authenticates SSE with Authorization Bearer header and never puts JWT in URL", async () => {
    const encoder = new TextEncoder();
    const chunks = [
      encoder.encode("event: connected\ndata: {\"status\":\"ok\"}\n\n"),
      encoder.encode("event: alert_created\ndata: {\"id\":99,\"alert_type\":\"DROWSY\"}\n\n"),
    ];
    let index = 0;

    const mockReader = {
      read: vi.fn(async () => {
        if (index < chunks.length) {
          return { value: chunks[index++], done: false };
        }
        return new Promise(() => {});
      }),
    };

    const fetchSpy = vi.spyOn(globalThis, "fetch").mockResolvedValue({
      ok: true,
      status: 200,
      body: { getReader: () => mockReader },
    });

    const onAlertCreated = vi.fn();
    const { getByTestId, unmount } = render(<StreamProbe onAlertCreated={onAlertCreated} />);

    await waitFor(() => {
      expect(getByTestId("connected").textContent).toBe("yes");
      expect(getByTestId("latest-id").textContent).toBe("99");
    });

    expect(fetchSpy).toHaveBeenCalledTimes(1);
    const [url, options] = fetchSpy.mock.calls[0];
    expect(url).toBe("/api/v1/events/stream");
    expect(url).not.toContain("token=");
    expect(options.headers.Authorization).toBe("Bearer test-admin-jwt-token");
    expect(options.headers.Accept).toBe("text/event-stream");
    expect(onAlertCreated).toHaveBeenCalledWith({ id: 99, alert_type: "DROWSY" });

    unmount();
  });
});
