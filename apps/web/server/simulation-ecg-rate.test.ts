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

describe("simulated ECG stream", () => {
  afterEach(() => vi.useRealTimers());

  it("sends as many samples per second as the sampleRate it declares", () => {
    vi.useFakeTimers();
    vi.spyOn(console, "log").mockImplementation(() => {});
    const sent: string[] = [];
    const ws = { readyState: 1, send: (m: string) => sent.push(m), on: () => {} };

    registerSimulationWS({} as Server);
    handlers.connection(ws);

    vi.advanceTimersByTime(1000); // first health tick fills the ECG buffer
    sent.length = 0;
    vi.advanceTimersByTime(10_000);

    const ecg = sent.map((m) => JSON.parse(m)).filter((m) => m.type === "ecg");
    const samples = ecg.reduce((n, m) => n + m.payload.samples.length, 0);
    expect(ecg[0].payload.sampleRate).toBe(250);
    expect(samples / 10).toBe(ecg[0].payload.sampleRate);
  });
});
