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
});

async function render() {
  const { default: BreathTest } = await import("../pages/BreathTest");
  return harness.render(BreathTest);
}

async function begin() {
  const { Button } = await import("../components/ui/button");
  await render();
  harness.withText(Button, "Begin Breath Test")[0].props.onClick();
}

describe("breath test without a result", () => {
  it("leaves Analyzing, reports the failure and stores nothing", async () => {
    const { toast } = await import("sonner");
    harness.data["devices.list"] = [{ id: 7, isConnected: true }];
    await begin();

    await vi.advanceTimersByTimeAsync(12_000);
    expect(await render()).toContain("Processing your breath sample");

    await vi.advanceTimersByTimeAsync(5_000);
    expect(await render()).toContain("Ready to Test");
    expect(toast.error).toHaveBeenCalledTimes(1);
    expect(harness.calls).toEqual([]);
  });

  it("keeps a result that arrived in time", async () => {
    const { toast } = await import("sonner");
    harness.data["devices.list"] = [{ id: 7, isConnected: true }];
    await begin();
    await vi.advanceTimersByTimeAsync(13_000);

    harness.sim.breathResult = { bac: 0.05, vocPpm: 130, result: "Clear", timestamp: 1 };
    await render();
    harness.effects.forEach((run) => run());
    await vi.advanceTimersByTimeAsync(10_000);

    expect(await render()).toContain("Breath analysis complete");
    expect(toast.error).not.toHaveBeenCalled();
    expect(harness.calls).toHaveLength(1);
    expect(harness.calls[0][1]).toMatchObject({ deviceId: 7, bacValue: 0.05, result: "Caution" });
  });

  it("says nothing after the user has left the page", async () => {
    const { toast } = await import("sonner");
    await begin();
    const cleanups = harness.effects.map((run) => run()).filter(Boolean) as Array<() => void>;
    await vi.advanceTimersByTimeAsync(5_000);
    cleanups.forEach((cleanup) => cleanup());
    await vi.advanceTimersByTimeAsync(20_000);
    expect(toast.error).not.toHaveBeenCalled();
  });
});
