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

describe("simulated BAC", () => {
  afterEach(() => {
    vi.restoreAllMocks();
    vi.useRealTimers();
  });

  it("decays after a sip", () => {
    const payloads = connect();
    const random = vi.spyOn(Math, "random").mockReturnValue(0.001); // below 0.005: a sip per tick
    vi.advanceTimersByTime(3000);
    expect(payloads("health").at(-1).bac).toBe(0.03);

    random.mockReturnValue(0.5); // no more sips
    vi.advanceTimersByTime(50_000); // 50 ticks of 0.0002
    expect(payloads("health").at(-1).bac).toBe(0.02);
  });
});
