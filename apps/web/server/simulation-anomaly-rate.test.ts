import { afterEach, describe, expect, it, vi } from "vitest";
import type { Server } from "http";

// Capture the "connection" handler instead of opening a real socket.
const handlers: Record<string, (ws: unknown) => void> = {};
vi.mock("ws", () => ({
  WebSocket: { OPEN: 1 },
  WebSocketServer: class {
    on(event: string, cb: (ws: unknown) => void) {
      handlers[event] = cb;
    }
  },
}));

import { registerSimulationWS } from "./simulation";

function connect() {
  vi.useFakeTimers();
  vi.spyOn(console, "log").mockImplementation(() => {});
  const sent: string[] = [];
  registerSimulationWS({} as Server);
  handlers.connection({ readyState: 1, send: (m: string) => sent.push(m), on: () => {} });
  return (type: string) => sent.map((m) => JSON.parse(m)).filter((m) => m.type === type).map((m) => m.payload);
}

describe("simulated rate anomalies", () => {
  afterEach(() => {
    vi.restoreAllMocks();
    vi.useRealTimers();
  });

  it.each([
    ["bradycardia", 0.4, 42, 52],
    ["tachycardia", 0.9, 115, 135],
  ])("keeps the %s rate for as long as the anomaly is reported", (anomaly, pick, low, high) => {
    const payloads = connect();
    const random = vi.spyOn(Math, "random").mockReturnValue(0.5);
    // evolveState draws: HR, SpO2, BAC, steps, battery, stress, anomaly trigger, type.
    for (const r of [0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.01, pick]) random.mockReturnValueOnce(r);
    vi.advanceTimersByTime(8000);

    const health = payloads("health");
    const during = health.filter((p) => p.anomaly === anomaly).map((p) => p.heartRate);
    expect(during).toHaveLength(5);
    expect(Math.min(...during)).toBeGreaterThanOrEqual(low);
    expect(Math.max(...during)).toBeLessThanOrEqual(high);

    const after = health.at(-1);
    expect(after.anomaly).toBeNull();
    expect(after.heartRate).toBeGreaterThanOrEqual(55);
    expect(after.heartRate).toBeLessThanOrEqual(105);
  });
});
