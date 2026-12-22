import { beforeEach, describe, expect, it, vi } from "vitest";
import { harness } from "./testing/pageHarness";

vi.mock("react", async () => (await import("./testing/pageHarness")).reactMock);
vi.mock("@/lib/trpc", async () => ({ trpc: (await import("./testing/pageHarness")).trpcMock }));
vi.mock("@/hooks/useSimulation", async () => {
  const { harness } = await import("./testing/pageHarness");
  return { useSimulation: () => harness.sim };
});
vi.mock("@/_core/hooks/useAuth", () => ({ useAuth: () => ({ user: { name: "Ada" }, logout() {} }) }));

beforeEach(() => {
  harness.reset();
});

async function settings(latest: object | undefined) {
  const { default: Settings } = await import("../pages/Settings");
  harness.data["devices.list"] = [{ id: 7, name: "Band", deviceType: "HEALTH-BAND Neuro", firmwareVersion: "1.0.0" }];
  harness.data["devices.getLatestFirmware"] = latest;
  return harness.render(Settings);
}

describe("firmware card", () => {
  it("offers nothing to install when no release is known", async () => {
    const html = await settings(undefined);
    expect(html).not.toContain("Update available");
    expect(html).not.toContain("Install Update");
  });

  it("offers a newer release", async () => {
    const html = await settings({ version: "1.1.0" });
    expect(html).toContain("Update available");
    expect(html).toContain("Install Update");
  });

  it("offers nothing when the device already has the latest release", async () => {
    const html = await settings({ version: "1.0.0" });
    expect(html).toContain("Up to date");
    expect(html).not.toContain("Install Update");
  });
});
