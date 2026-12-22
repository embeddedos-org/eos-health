import { beforeEach, describe, expect, it, vi } from "vitest";
import { harness } from "./testing/pageHarness";

vi.mock("react", async () => (await import("./testing/pageHarness")).reactMock);
vi.mock("@/lib/trpc", async () => ({ trpc: (await import("./testing/pageHarness")).trpcMock }));
vi.mock("@/hooks/useSimulation", async () => {
  const { harness } = await import("./testing/pageHarness");
  return { useSimulation: () => harness.sim };
});
vi.mock("sonner", () => ({ toast: { success: vi.fn(), error: vi.fn() } }));

beforeEach(() => {
  harness.reset();
  vi.clearAllMocks();
  vi.useFakeTimers();
  vi.stubGlobal("requestAnimationFrame", () => 0);
  vi.stubGlobal("cancelAnimationFrame", () => {});
});

async function record(seconds: number) {
  const { default: ECGViewer } = await import("../pages/ECGViewer");
  const { Button } = await import("../components/ui/button");
  harness.render(ECGViewer);
  harness.withText(Button, "Start Recording")[0].props.onClick();
  harness.render(ECGViewer);
  const cleanups = harness.effects.map((effect) => effect());
  await vi.advanceTimersByTimeAsync(seconds * 1000);
  cleanups.forEach((cleanup) => cleanup?.());
  harness.render(ECGViewer);
  harness.withText(Button, "Stop &")[0].props.onClick();
}

describe("ECG recording", () => {
  it("is not stored when no signal arrived", async () => {
    const { toast } = await import("sonner");
    harness.sim.connected = false;
    harness.data["devices.list"] = [{ id: 7, isConnected: true }];
    await record(60);
    expect(harness.calls).toEqual([]);
    expect(toast.error).toHaveBeenCalledTimes(1);
  });

  it("tells the user when there is no device to store it under", async () => {
    const { toast } = await import("sonner");
    harness.data["devices.list"] = [];
    await record(60);
    expect(harness.calls).toEqual([]);
    expect(toast.error).toHaveBeenCalledTimes(1);
  });

  it("is stored with its length when connected", async () => {
    harness.data["devices.list"] = [{ id: 7, isConnected: true }];
    await record(60);
    expect(harness.calls).toHaveLength(1);
    expect(harness.calls[0][1]).toMatchObject({ deviceId: 7, durationSeconds: 60 });
  });
});
