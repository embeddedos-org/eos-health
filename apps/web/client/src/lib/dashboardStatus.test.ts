import { beforeEach, describe, expect, it, vi } from "vitest";
import { harness } from "./testing/pageHarness";

vi.mock("react", async () => (await import("./testing/pageHarness")).reactMock);
vi.mock("@/lib/trpc", async () => ({ trpc: (await import("./testing/pageHarness")).trpcMock }));
vi.mock("@/hooks/useSimulation", async () => {
  const { harness } = await import("./testing/pageHarness");
  return { useSimulation: () => harness.sim };
});

beforeEach(() => {
  harness.reset();
});

const frame = (over: object) => ({
  heartRate: 70, spo2: 98, bac: 0, steps: 10, battery: 80, stressLevel: 30, sleepScore: 80,
  deviceType: "HEALTH-BAND Neuro", connected: true, anomaly: null, timestamp: 1, ...over,
});

async function dashboard(health: object | null) {
  const { default: Dashboard } = await import("../pages/Dashboard");
  harness.sim.health = health;
  return harness.render(Dashboard);
}

describe("dashboard status labels", () => {
  it("does not say Sinus Rhythm during an anomaly", async () => {
    expect(await dashboard(frame({ anomaly: "afib" }))).not.toContain("Sinus Rhythm");
    expect(await dashboard(frame({}))).toContain("Sinus Rhythm");
  });

  it.each([[0.039, "Sober"], [0.04, "Caution"], [0.079, "Caution"], [0.08, "Alert"]])(
    "labels a BAC of %s as %s", async (bac, label) => {
      const html = await dashboard(frame({ bac }));
      expect(html).toContain(`>${label}</span>`);
      if (label !== "Sober") expect(html).not.toContain("Sober");
    });

  it("claims neither before the first reading", async () => {
    const html = await dashboard(null);
    expect(html).not.toContain("Sinus Rhythm");
    expect(html).not.toContain("Sober");
  });
});
