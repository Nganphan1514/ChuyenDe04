import { describe, expect, it } from "vitest";
import { formatTime, fromScheduleField, timestamp, toScheduleField } from "../fleetTime";

describe("fleetTime utilities", () => {
  it("parses naive UTC timestamps and formats them in Asia/Ho_Chi_Minh", () => {
    const ms = timestamp("2026-12-12T00:00:00");
    expect(Number.isFinite(ms)).toBe(true);
    expect(toScheduleField("2026-12-12T00:00:00Z")).toBe("2026-12-12T07:00:00");
    expect(formatTime("2026-12-12T00:00:00Z")).toContain("07:00");
  });

  it("handles missing or invalid values safely", () => {
    expect(Number.isNaN(timestamp(null))).toBe(true);
    expect(formatTime(null)).toBe("Chưa có thời gian");
    expect(toScheduleField(undefined)).toBe("");
  });

  it("round-trips Vietnam schedule field timestamps", () => {
    const ms = fromScheduleField("2026-12-12T08:30:00");
    expect(ms).toBe(Date.parse("2026-12-12T01:30:00Z"));
  });
});
