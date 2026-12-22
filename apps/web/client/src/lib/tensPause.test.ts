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
  vi.useFakeTimers();
});

async function render() {
  const { default: TENSControl } = await import("../pages/TENSControl");
  return harness.render(TENSControl);
}

async function click(label: string) {
  await render();
  harness.withText("button", label)[0].props.onClick();
  await render();
}

/** Run the page's effects for `seconds`, then clean them up as React would. */
async function run(seconds: number) {
  await render();
  const cleanups = harness.effects.map((effect) => effect());
  await vi.advanceTimersByTimeAsync(seconds * 1000);
  cleanups.forEach((cleanup) => cleanup?.());
}

async function pausedAfter(seconds: number) {
  harness.data["devices.list"] = [{ id: 7, deviceType: "HEALTH-BAND Neuro", isConnected: true }];
  await click("Start Session");
  await run(seconds);
  await click("Pause");
}

describe("paused TENS session", () => {
  it("continues from where it stopped", async () => {
    await pausedAfter(90);
    expect(await render()).toContain("Session Paused");
    await click("Resume");
    await run(30);
    expect(await render()).toContain(">02:00</span>");
  });

  it("can be saved with the time delivered so far", async () => {
    await pausedAfter(90);
    await click("Stop &");
    const saved = harness.calls.filter(([path]) => path === "tens.saveSession");
    expect(saved).toHaveLength(1);
    expect(saved[0][1]).toMatchObject({ deviceId: 7, durationSeconds: 90 });
    expect(await render()).toContain("Start Session");
  });
});
