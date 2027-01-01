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

type Device = { connectionType: "BLE" | "USB-C" | "Wi-Fi" | null; isConnected: boolean };

/** What the Connectivity section says in the row with the given label. */
async function row(label: "Wi-Fi Sync" | "USB-C Wired", devices: Device[] | undefined) {
  const { default: Settings } = await import("../pages/Settings");
  harness.data["devices.list"] = devices?.map((d, i) => ({
    id: i + 1, name: `Device ${i + 1}`, deviceType: "HEALTH-BAND Neuro", firmwareVersion: "1.0.0", ...d,
  }));
  const html = harness.render(Settings);
  const start = html.indexOf(`>${label}<`);
  if (start < 0) throw new Error(`no "${label}" row on the page`);
  // The row ends where the next settings row begins
  const rest = html.slice(start);
  const end = rest.indexOf('<div class="flex items-center gap-4');
  if (end < 0) throw new Error(`no row after "${label}"`);
  const status = rest.slice(0, end).match(/>(Connected|Not connected)</g) ?? [];
  if (status.length !== 1) throw new Error(`expected one status in the "${label}" row, found ${status.length}`);
  return status[0].slice(1, -1);
}

const usb = (isConnected: boolean): Device => ({ connectionType: "USB-C", isConnected });
const wifi = (isConnected: boolean): Device => ({ connectionType: "Wi-Fi", isConnected });
const ble = (isConnected: boolean): Device => ({ connectionType: "BLE", isConnected });

describe("Connectivity", () => {
  describe("Wi-Fi Sync", () => {
    it("not connected before the device list loads", async () => {
      expect(await row("Wi-Fi Sync", undefined)).toBe("Not connected");
    });

    it("not connected with no device paired", async () => {
      expect(await row("Wi-Fi Sync", [])).toBe("Not connected");
    });

    it("not connected when only other links are connected", async () => {
      expect(await row("Wi-Fi Sync", [ble(true), usb(true)])).toBe("Not connected");
    });

    it("not connected when the Wi-Fi device is offline", async () => {
      expect(await row("Wi-Fi Sync", [wifi(false), ble(true)])).toBe("Not connected");
    });

    it("connected when a Wi-Fi device is connected", async () => {
      expect(await row("Wi-Fi Sync", [ble(false), wifi(true)])).toBe("Connected");
    });
  });

  describe("USB-C Wired", () => {
    it("not connected with no device paired", async () => {
      expect(await row("USB-C Wired", [])).toBe("Not connected");
    });

    it("not connected when the USB-C device is offline", async () => {
      expect(await row("USB-C Wired", [usb(false), wifi(true)])).toBe("Not connected");
    });

    it("connected when a USB-C device is connected", async () => {
      expect(await row("USB-C Wired", [usb(true)])).toBe("Connected");
    });

    it("connected when it is one of several connected devices", async () => {
      expect(await row("USB-C Wired", [ble(true), wifi(true), usb(true)])).toBe("Connected");
    });
  });

  it("does not count a device with no stored link", async () => {
    const devices: Device[] = [{ connectionType: null, isConnected: true }];
    expect(await row("Wi-Fi Sync", devices)).toBe("Not connected");
    expect(await row("USB-C Wired", devices)).toBe("Not connected");
  });
});
