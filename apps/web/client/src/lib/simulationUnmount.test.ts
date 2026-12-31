import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { harness } from "./testing/pageHarness";

vi.mock("react", async () => (await import("./testing/pageHarness")).reactMock);

class FakeWebSocket {
  static OPEN = 1;
  static opened: FakeWebSocket[] = [];
  readyState = FakeWebSocket.OPEN;
  onclose: (() => void) | null = null;
  constructor() { FakeWebSocket.opened.push(this); }
  close() {
    this.readyState = 3;
    this.onclose?.();
  }
}

async function mount() {
  const { useSimulation } = await import("../hooks/useSimulation");
  harness.render(() => { useSimulation(); return null; });
  return harness.effects[0]() as () => void;
}

beforeEach(() => {
  harness.reset();
  FakeWebSocket.opened = [];
  vi.useFakeTimers();
  vi.stubGlobal("WebSocket", FakeWebSocket);
  vi.stubGlobal("window", { location: { protocol: "http:", host: "localhost" } });
});

afterEach(() => {
  vi.useRealTimers();
  vi.unstubAllGlobals();
});

describe("useSimulation", () => {
  it("opens no new socket after the component unmounts", async () => {
    const unmount = await mount();
    expect(FakeWebSocket.opened).toHaveLength(1);
    unmount();
    vi.advanceTimersByTime(10_000);
    expect(FakeWebSocket.opened).toHaveLength(1);
    expect(FakeWebSocket.opened[0].readyState).toBe(3);
  });

  it("still reconnects when the connection drops while mounted", async () => {
    await mount();
    FakeWebSocket.opened[0].close();
    vi.advanceTimersByTime(2_000);
    expect(FakeWebSocket.opened).toHaveLength(2);
  });
});
