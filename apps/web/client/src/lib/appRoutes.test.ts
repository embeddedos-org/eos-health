import { beforeEach, describe, expect, it, vi } from "vitest";
import { harness } from "./testing/pageHarness";

vi.mock("react", async () => (await import("./testing/pageHarness")).reactMock);
vi.mock("@/lib/trpc", async () => ({ trpc: (await import("./testing/pageHarness")).trpcMock }));
vi.mock("@/hooks/useSimulation", async () => {
  const { harness } = await import("./testing/pageHarness");
  return { useSimulation: () => harness.sim };
});
vi.mock("@/_core/hooks/useAuth", () => ({
  useAuth: () => ({ user: { name: "Ada" }, isAuthenticated: true, loading: false }),
}));
vi.mock("@/const", () => ({ getLoginUrl: () => "/login" }));

beforeEach(() => {
  harness.reset();
});

async function visit(path: string) {
  const { default: App } = await import("../App");
  harness.path = path;
  return harness.render(App);
}

describe("app routes", () => {
  it.each([
    ["/app", "Dashboard"],
    ["/app/dashboard", "Dashboard"],
    ["/app/devices", "Connectivity Hub"],
    ["/app/ecg", "ECG Viewer"],
    ["/app/breath-test", "Breath Test"],
    ["/app/tens", "TENS Control"],
    ["/app/gesture-trainer", "Gesture Trainer"],
    ["/app/vault", "Data Vault"],
    ["/app/products", "Product Intelligence"],
    ["/app/products/health-band-neuro", "Product Intelligence"],
    ["/app/settings", "Settings"],
  ])("%s shows %s", async (path, heading) => {
    expect(await visit(path)).toMatch(new RegExp(`<h1[^>]*>${heading}</h1>`));
  });

  it("still shows 404 for a path that only starts with the same letters", async () => {
    expect(await visit("/appendix")).toContain("404");
  });
});
