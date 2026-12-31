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

describe("simulated ECG beats", () => {
  afterEach(() => {
    vi.restoreAllMocks();
    vi.useRealTimers();
  });

  it("spaces the R peaks by the heart rate it reports", () => {
    const payloads = connect();
    vi.spyOn(Math, "random").mockReturnValue(0.5); // no noise, constant 68 bpm
    vi.advanceTimersByTime(12_000);

    const heartRate = payloads("health").at(-1).heartRate;
    const ecg: number[] = payloads("ecg").flatMap((p) => p.samples);
    const peaks = ecg.flatMap((v, i) => (v > 0.9 && v > ecg[i - 1] && v >= ecg[i + 1] ? [i] : []));
    const rr = peaks.slice(1).map((p, i) => p - peaks[i]);

    expect(rr.length).toBeGreaterThan(8);
    expect(new Set(rr)).toEqual(new Set([Math.round((250 * 60) / heartRate)]));
  });
});
