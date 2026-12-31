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

async function record() {
  const { default: GestureTrainer } = await import("../pages/GestureTrainer");
  harness.data["devices.list"] = [{ id: 7, deviceType: "HEALTH-BAND Neuro", isConnected: true }];
  harness.data["semg.getGestures"] = [{ id: 1, label: "Fist", sampleCount: 20 }];
  harness.render(GestureTrainer);
  harness.withText("button", "Record Samples")[0].props.onClick({ stopPropagation() {} });
  await vi.advanceTimersByTimeAsync(5_000);
  return harness.render(GestureTrainer);
}

describe("saving gesture samples", () => {
  it("shows the error, not success, when the save fails", async () => {
    const { toast } = await import("sonner");
    harness.mutationError = new Error("DB unavailable");
    expect(await record()).not.toContain("classifier updated");
    expect(toast.success).not.toHaveBeenCalled();
    expect(toast.error).toHaveBeenCalledWith("DB unavailable");
  });

  it("confirms samples that were saved", async () => {
    const { toast } = await import("sonner");
    expect(await record()).toContain("classifier updated");
    expect(harness.calls[0]).toMatchObject(["semg.updateGesture", { id: 1, sampleCount: 30 }]);
    expect(toast.success).toHaveBeenCalledTimes(1);
  });
});
