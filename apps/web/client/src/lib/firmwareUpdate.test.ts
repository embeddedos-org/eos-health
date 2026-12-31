import { beforeEach, describe, expect, it, vi } from "vitest";
import { harness } from "./testing/pageHarness";

vi.mock("react", async () => (await import("./testing/pageHarness")).reactMock);
vi.mock("@/lib/trpc", async () => ({ trpc: (await import("./testing/pageHarness")).trpcMock }));
vi.mock("@/hooks/useSimulation", async () => {
  const { harness } = await import("./testing/pageHarness");
  return { useSimulation: () => harness.sim };
});
vi.mock("@/_core/hooks/useAuth", () => ({ useAuth: () => ({ user: { name: "Ada" }, logout() {} }) }));
vi.mock("sonner", () => ({ toast: { success: vi.fn(), error: vi.fn() } }));

beforeEach(() => {
  harness.reset();
  vi.clearAllMocks();
  vi.useFakeTimers();
});

async function render() {
  const { default: Settings } = await import("../pages/Settings");
  return harness.render(Settings);
}

async function installUpdate() {
  harness.data["devices.list"] = [{ id: 7, name: "Band", deviceType: "HEALTH-BAND Neuro", firmwareVersion: "1.0.0" }];
  harness.data["devices.getLatestFirmware"] = { version: "1.1.0" };
  await render();
  harness.withText("button", "Install Update")[0].props.onClick();
  await vi.advanceTimersByTimeAsync(6_000);
}

describe("firmware update", () => {
  it("does not claim success when the server rejects it", async () => {
    const { toast } = await import("sonner");
    harness.mutationError = new Error("DB unavailable");
    await installUpdate();
    const html = await render();
    expect(html).not.toContain("Firmware updated successfully");
    expect(html).toContain("Install Update");
    expect(toast.error).toHaveBeenCalledWith("DB unavailable");
  });

  it("reports success and refreshes the device list once saved", async () => {
    await installUpdate();
    expect(harness.calls).toEqual([["devices.update", { id: 7, firmwareVersion: "1.1.0" }]]);
    expect(await render()).toContain("Firmware updated successfully");
    expect(harness.refreshed).toContain("devices.list");
  });
});
