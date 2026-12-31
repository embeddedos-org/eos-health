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

async function dashboard(health: object | null) {
  const { default: Dashboard } = await import("../pages/Dashboard");
  harness.sim.health = health;
  const html = harness.render(Dashboard);
  const cards = harness.elements.filter((e) => e.type.name === "MetricCard");
  return { html, cards: Object.fromEntries(cards.map((c) => [c.props.label, c.props])) };
}

describe("dashboard before the first reading", () => {
  it("shows no numbers for vitals", async () => {
    const { html, cards } = await dashboard(null);
    for (const label of ["HR", "SpO₂", "Steps", "Calories"]) expect(cards[label].value).toBe("—");
    expect(cards.HR.spark).toEqual([]);
    expect(cards["SpO₂"].spark).toEqual([]);
    expect(html).toContain("No data");
    expect(html).not.toMatch(/Excellent|0\.000|14\.9|82<!-- -->%/);
  });

  it("shows the readings once they arrive", async () => {
    const { html, cards } = await dashboard({
      heartRate: 71, spo2: 97.4, bac: 0.012, steps: 5000, battery: 64, stressLevel: 30, sleepScore: 86,
      deviceType: "HEALTH-BAND Neuro", connected: true, anomaly: null, timestamp: 1,
    });
    expect(cards.HR.value).toBe(71);
    expect(cards["SpO₂"].value).toBe("97.4");
    expect(cards.Steps.value).toBe((5000).toLocaleString());
    expect(cards.Calories.value).toBe("200");
    expect(html).toContain("0.012");
    expect(html).toContain("Excellent");
  });
});
