/**
 * The "Live" panel in the app sidebar, fed by the simulation socket.
 *
 * There is no DOM in this test setup, so the layout is called as a plain
 * function and its element tree searched for the panel, which is then called
 * the same way. React's hooks are replaced by stand-ins that keep state in an
 * array and collect the effects; the socket by a fake that the test drives
 * with the message the server sends (server/simulation.ts).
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
    if (!(i in h.state)) h.state[i] = initial;
    const set = (next: any) => {
      h.state[i] = typeof next === "function" ? next(h.state[i]) : next;
    };
    return [h.state[i], set];
  },
  useEffect: (effect: () => unknown) => { h.effects.push(effect); },
}));
vi.mock("@/_core/hooks/useAuth", () => ({
  useAuth: () => ({ user: { name: "Test User", email: "t@example.com" }, isAuthenticated: true, loading: false }),
}));
vi.mock("@/const", () => ({ getLoginUrl: () => "/login" }));
vi.mock("@/lib/trpc", () => ({
  trpc: { auth: { logout: { useMutation: () => ({ mutate: vi.fn(), isPending: false }) } } },
}));
vi.mock("lucide-react", () => ({
  Activity: "i", Battery: "i", Bluetooth: "i", Brain: "i", ChevronRight: "i",
  Database: "i", FileText: "i", FlaskConical: "i", Heart: "i",
  LogOut: "i", Menu: "i", Settings: "i", Waves: "i", X: "i", Zap: "i",
}));
vi.mock("wouter", () => ({ Link: "a", useLocation: () => ["/app"] }));

import AppLayout from "../client/src/components/AppLayout";

// The test setup compiles JSX to React.createElement() calls.
vi.stubGlobal("React", React);

type Node = { type: any; props: any };

function findByName(node: unknown, name: string): Node | undefined {
  if (!node || typeof node !== "object") return undefined;
  if (Array.isArray(node)) {
    for (const child of node) {
      const found = findByName(child, name);
      if (found) return found;
    }
    return undefined;
  }
  const el = node as Node;
  if (typeof el.type === "function" && el.type.name === name) return el;
  return findByName(el.props?.children, name);
}

class FakeSocket {
  onopen: (() => void) | null = null;
  onclose: (() => void) | null = null;
  onmessage: ((e: { data: string }) => void) | null = null;
  constructor(public url: string) { h.sockets.push(this); }
  close() {}
}

function renderLivePanel() {
  const panel = findByName(AppLayout({ children: null }), "LiveStatusBar");
  expect(panel).toBeDefined();
  // Render the panel on its own: fresh hook state, then run its effect.
  h.state = [];
  h.cursor = 0;
  h.effects = [];
  panel!.type(panel!.props);
  h.effects.forEach(run => run());
  const socket = h.sockets.find(s => s.url.endsWith("/api/ws/simulate"));
  expect(socket).toBeDefined();
  return socket;
}

describe("sidebar Live panel", () => {
  beforeEach(() => {
    h.state = [];
    h.cursor = 0;
    h.effects = [];
    h.sockets = [];
    vi.stubGlobal("window", { location: { protocol: "http:", host: "localhost:3000", href: "/app" } });
    vi.stubGlobal("WebSocket", FakeSocket);
  });

  it("shows the heart rate, battery and device of a health message", () => {
    const socket = renderLivePanel();
    socket.onopen?.();
    socket.onmessage({
      data: JSON.stringify({
        type: "health",
        payload: { heartRate: 112, spo2: 97, battery: 41, deviceType: "HEALTH-BAND Neuro", timestamp: 1 },
      }),
    });
    // useState order in LiveStatusBar: hr, connected, battery, deviceName.
    expect(h.state).toEqual([112, true, 41, "HEALTH-BAND Neuro"]);
  });

  it("keeps its values on other message types", () => {
    const socket = renderLivePanel();
    socket.onmessage({ data: JSON.stringify({ type: "ecg", payload: { samples: [0.1] } }) });
    expect(h.state).toEqual([68, false, 82, "EoS Device"]);
  });
});
