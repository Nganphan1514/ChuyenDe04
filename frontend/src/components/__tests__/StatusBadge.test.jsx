import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";
import StatusBadge from "../StatusBadge";

afterEach(cleanup);

describe("StatusBadge", () => {
  it("renders alert and device health statuses with appropriate tone classes", () => {
    const { rerender } = render(<StatusBadge status="NEW" />);
    const badge = screen.getByText("NEW");
    expect(badge.className).toContain("text-red-300");

    rerender(<StatusBadge status="ONLINE_HEALTHY" />);
    expect(screen.getByText("ONLINE_HEALTHY").className).toContain("text-emerald-300");

    rerender(<StatusBadge status="ONLINE_DEGRADED" />);
    expect(screen.getByText("ONLINE_DEGRADED").className).toContain("text-amber-300");
  });

  it("renders fallback em-dash when status is omitted", () => {
    render(<StatusBadge />);
    expect(screen.getByText("—")).toBeTruthy();
  });
});
