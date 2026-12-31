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
});

async function render() {
  const { default: DataVault } = await import("../pages/DataVault");
  harness.data["devices.list"] = [{ id: 7, name: "Band" }, { id: 9, name: "Key" }];
  harness.render(DataVault);
}

async function upload() {
  await render();
  const input = harness.elements.find((e) => e.type === "input" && e.props.type === "file")!;
  input.props.onChange({ target: { files: [{ name: "a.csv", size: 12 }], value: "a.csv" } });
  return harness.calls[0][1];
}

describe("vault upload", () => {
  it("goes to the device the vault is filtered to", async () => {
    await render();
    harness.elements.find((e) => e.type === "select")!.props.onChange({ target: { value: "9" } });
    expect(await upload()).toMatchObject({ deviceId: 9, fileName: "a.csv" });
  });

  it("goes to the first device when all devices are shown", async () => {
    expect(await upload()).toMatchObject({ deviceId: 7 });
  });
});
