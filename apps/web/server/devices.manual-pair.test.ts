/**
 * The Manual Pair dialog of the Devices page, before and after a pairing.
 *
 * There is no DOM in this test setup, so the dialog is called as a plain
 * function. React's state hook is replaced by one that keeps the values in an
 * array, and the UI components by their names.
 */
import * as React from "react";
import { beforeEach, describe, expect, it, vi } from "vitest";

const h = vi.hoisted(() => ({
  state: [] as unknown[],
  cursor: 0,
  pair: [] as any[],
  mutate: vi.fn(),
  listed: vi.fn(),
  toast: { success: vi.fn(), error: vi.fn() },
}));

vi.mock("react", async (original) => ({
  ...(await original<typeof import("react")>()),
  useEffect: () => {},
  useState: (initial: unknown) => {
    const i = h.cursor++;
    if (!(i in h.state)) h.state[i] = initial;
    const set = (next: any) => {
      h.state[i] = typeof next === "function" ? next(h.state[i]) : next;
    };
    return [h.state[i], set];
  },
}));

vi.mock("@/lib/trpc", () => {
  const mutation = () => ({ mutate: vi.fn(), isPending: false });
  return {
    trpc: {
      useUtils: () => ({ devices: { list: { invalidate: h.listed } } }),
      devices: {
        list: { useQuery: () => ({ data: [], isLoading: false }) },
        delete: { useMutation: mutation },
        update: { useMutation: mutation },
        pair: {
          useMutation: (options: any) => {
            h.pair.push(options);
            return { mutate: h.mutate, isPending: false };
          },
        },
      },
    },
  };
});
vi.mock("@/hooks/useSimulation", () => ({
  useSimulation: () => ({ connected: false, health: null, setDevice: vi.fn() }),
}));
vi.mock("sonner", () => ({ toast: h.toast }));
vi.mock("@/lib/utils", () => ({ cn: () => "" }));
vi.mock("lucide-react", () => ({
  Battery: "i", Bluetooth: "i", Check: "i", Plus: "i", Radio: "i", Signal: "i",
  Trash2: "i", Usb: "i", Wifi: "i", X: "i", Zap: "i",
}));
vi.mock("@/components/ui/button", () => ({ Button: "button" }));
vi.mock("@/components/ui/dialog", () => ({
  Dialog: "dialog", DialogContent: "div", DialogHeader: "div", DialogTitle: "div", DialogTrigger: "div",
}));
vi.mock("@/components/ui/input", () => ({ Input: "input" }));
vi.mock("@/components/ui/label", () => ({ Label: "label" }));
vi.mock("@/components/ui/select", () => ({
  Select: "select", SelectContent: "div", SelectItem: "div", SelectTrigger: "div", SelectValue: "div",
}));
vi.mock("@/components/ui/tabs", () => ({
  Tabs: "div", TabsContent: "div", TabsList: "div", TabsTrigger: "div",
}));
vi.mock("@/components/ui/progress", () => ({ Progress: "div" }));

import Devices from "../client/src/pages/Devices";

// The test setup compiles JSX to React.createElement() calls.
vi.stubGlobal("React", React);

type Node = { type: any; props: any };

/** All elements of a rendered tree, outermost first. */
function elements(node: any): Node[] {
  if (Array.isArray(node)) return node.flatMap(elements);
  if (!node || typeof node !== "object" || !node.props) return [];
  return [node, ...elements(node.props.children)];
}

function text(node: any): string {
  if (Array.isArray(node)) return node.map(text).join("");
  if (typeof node === "string" || typeof node === "number") return String(node);
  return node?.props ? text(node.props.children) : "";
}

describe("Manual Pair dialog", () => {
  let dialog: Node;

  const render = () => {
    h.cursor = 0;
    h.pair = [];
    return dialog.type(dialog.props);
  };
  const all = (type: string) => elements(render()).filter(e => e.type === type);
  /** A text field of the form, found by its placeholder. */
  const field = (placeholder: string) => {
    const found = all("input").find(e => e.props.placeholder === placeholder);
    if (!found) throw new Error(`no field "${placeholder}"`);
    return found;
  };
  const name = () => field("My HEALTH-BAND Neuro");
  const serial = () => field("HBN-2024-XXXX");
  const type = (input: () => Node, value: string) => input().props.onChange({ target: { value } });
  /** The device type and connection type selects, in the order of the form. */
  const selects = () => all("select");
  const pairButton = () => {
    const found = all("button").find(e => text(e).includes("Pair Device"));
    if (!found) throw new Error(`no "Pair Device" button on: ${text(render())}`);
    return found;
  };
  const isOpen = () => all("dialog")[0].props.open;
  /** Fill in the form for a first device and send it. */
  const pairFirstDevice = () => {
    all("dialog")[0].props.onOpenChange(true);
    selects()[0].props.onValueChange("HEALTH-KEY ULTRA");
    type(name, "Desk key");
    type(serial, "HKU-2024-7B1C");
    selects()[1].props.onValueChange("USB-C");
    pairButton().props.onClick();
  };

  beforeEach(() => {
    h.toast.error.mockClear();
    h.toast.success.mockClear();
    h.mutate.mockClear();
    h.listed.mockClear();
    h.state = [];
    h.cursor = 0;
    const found = elements(Devices()).find(e => e.type?.name === "PairDialog");
    if (!found) throw new Error("no Manual Pair dialog on the page");
    dialog = found;
    h.state = [];
  });

  it("starts closed, empty and with the Pair button off", () => {
    expect(isOpen()).toBe(false);
    expect(name().props.value).toBe("");
    expect(serial().props.value).toBe("");
    expect(selects().map(s => s.props.value)).toEqual(["HEALTH-BAND Neuro", "BLE"]);
    expect(pairButton().props.disabled).toBe(true);
  });

  it("sends what was entered", () => {
    pairFirstDevice();
    expect(h.mutate).toHaveBeenCalledTimes(1);
    expect(h.mutate).toHaveBeenCalledWith({
      deviceType: "HEALTH-KEY ULTRA",
      name: "Desk key",
      serialNumber: "HKU-2024-7B1C",
      connectionType: "USB-C",
    });
  });

  it("closes and refreshes the device list after a pairing", () => {
    pairFirstDevice();
    render();
    h.pair[0].onSuccess({ success: true });
    expect(h.toast.success).toHaveBeenCalledWith("Device paired successfully");
    expect(isOpen()).toBe(false);
    expect(h.listed).toHaveBeenCalledTimes(1);
  });

  it("keeps the entries and stays open when the pairing fails", () => {
    pairFirstDevice();
    render();
    h.pair[0].onError(new Error("Database not available"));
    expect(h.toast.error).toHaveBeenCalledWith("Database not available");
    expect(isOpen()).toBe(true);
    expect(name().props.value).toBe("Desk key");
    expect(serial().props.value).toBe("HKU-2024-7B1C");
    expect(selects().map(s => s.props.value)).toEqual(["HEALTH-KEY ULTRA", "USB-C"]);
  });

  describe("opened again after a pairing", () => {
    beforeEach(() => {
      pairFirstDevice();
      render();
      h.pair[0].onSuccess({ success: true });
      all("dialog")[0].props.onOpenChange(true);
      h.mutate.mockClear();
    });

    it("has an empty name field", () => {
      expect(name().props.value).toBe("");
    });

    it("has an empty serial number field", () => {
      expect(serial().props.value).toBe("");
    });

    it("shows the first device and connection type", () => {
      expect(selects().map(s => s.props.value)).toEqual(["HEALTH-BAND Neuro", "BLE"]);
    });

    it("has the Pair button off until a name is entered", () => {
      expect(pairButton().props.disabled).toBe(true);
      type(name, "Wrist band");
      expect(pairButton().props.disabled).toBe(false);
    });

    it("does not send the last serial number", () => {
      type(name, "Wrist band");
      pairButton().props.onClick();
      expect(h.mutate).toHaveBeenCalledTimes(1);
      expect(h.mutate.mock.calls[0][0].serialNumber).toBe("");
      expect(h.mutate.mock.calls[0][0].name).toBe("Wrist band");
    });
  });
});
