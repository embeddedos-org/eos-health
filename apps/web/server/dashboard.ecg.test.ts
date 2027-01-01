/**
 * The Live ECG strip on the Dashboard, fed by the simulation socket.
 *
 * There is no DOM in this test setup, so the page is called as a plain
 * function. React's hooks are replaced by stand-ins that keep state in an
 * array and collect the effects, and the socket by a fake that the test
 * drives with the message the server sends (server/simulation.ts).
 */
import * as React from "react";
import { beforeEach, describe, expect, it, vi } from "vitest";

const h = vi.hoisted(() => ({
  state: [] as unknown[],
  cursor: 0,
  effects: [] as (() => unknown)[],
  sockets: [] as any[],
}));

vi.mock("react", async (original) => ({
  ...(await original<typeof import("react")>()),
  useState: (initial: unknown) => {
    const i = h.cursor++;
    if (!(i in h.state)) h.state[i] = typeof initial === "function" ? (initial as any)() : initial;
    const set = (next: any) => {
      h.state[i] = typeof next === "function" ? next(h.state[i]) : next;
    };
    return [h.state[i], set];
  },
  useRef: (initial: unknown) => ({ current: initial }),
  useEffect: (effect: () => unknown) => { h.effects.push(effect); },
}));
vi.mock("@/hooks/useSimulation", () => ({
  useSimulation: () => ({ health: null, connected: false, anomalyLog: [] }),
}));
vi.mock("lucide-react", () => ({
  Activity: "i", AlertTriangle: "i", ArrowUpRight: "i", Battery: "i", Bluetooth: "i",
  Brain: "i", ChevronRight: "i", Flame: "i", Heart: "i", Moon: "i", Wind: "i", Zap: "i",
}));
vi.mock("wouter", () => ({ Link: "a" }));

import Dashboard from "../client/src/pages/Dashboard";

// The test setup compiles JSX to React.createElement() calls.
vi.stubGlobal("React", React);

class FakeSocket {
  onmessage: ((e: { data: string }) => void) | null = null;
  constructor(public url: string) { h.sockets.push(this); }
  close() {}
}

describe("Dashboard live ECG", () => {
  beforeEach(() => {
    h.state = [];
    h.cursor = 0;
    h.effects = [];
    h.sockets = [];
    vi.stubGlobal("window", { location: { protocol: "http:", host: "localhost:3000" } });
    vi.stubGlobal("WebSocket", FakeSocket);
  });

  it("adds the samples of an ecg message to the strip", () => {
    Dashboard();
    h.effects.forEach(run => run());
    const socket = h.sockets.find(s => s.url.endsWith("/api/ws/simulate"));
    expect(socket).toBeDefined();

    // useState order in Dashboard: hrSpark, spo2Spark, ecgBuf.
    expect(h.state[2]).toEqual([]);
    socket.onmessage({
      data: JSON.stringify({ type: "ecg", payload: { samples: [0.1, 0.2, 0.9], sampleRate: 250 } }),
    });
    expect(h.state[2]).toEqual([0.1, 0.2, 0.9]);
  });

  it("ignores other message types", () => {
    Dashboard();
    h.effects.forEach(run => run());
    const socket = h.sockets.find(s => s.url.endsWith("/api/ws/simulate"));
    socket.onmessage({ data: JSON.stringify({ type: "status", payload: { connected: true } }) });
    expect(h.state[2]).toEqual([]);
  });
});
