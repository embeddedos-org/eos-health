/**
 * The Bluetooth scan panel of the Devices page after a pairing request.
 *
 * There is no DOM in this test setup, so the panel is called as a plain
 * function. React's state hook is replaced by one that keeps the values in an
 * array, and the UI components by their names.
 */
import * as React from "react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

const h = vi.hoisted(() => ({
  state: [] as unknown[],
  cursor: 0,
  pair: [] as any[],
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
      useUtils: () => ({ devices: { list: { invalidate: vi.fn() } } }),
      devices: {
        list: { useQuery: () => ({ data: [], isLoading: false }) },
        delete: { useMutation: mutation },
        update: { useMutation: mutation },
        pair: {
          useMutation: (options: any) => {
            h.pair.push(options);
            return mutation();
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
  Dialog: "div", DialogContent: "div", DialogHeader: "div", DialogTitle: "div", DialogTrigger: "div",
}));
vi.mock("@/components/ui/input", () => ({ Input: "input" }));
vi.mock("@/components/ui/label", () => ({ Label: "label" }));
vi.mock("@/components/ui/select", () => ({
  Select: "div", SelectContent: "div", SelectItem: "div", SelectTrigger: "div", SelectValue: "div",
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

describe("Devices page, Bluetooth pairing", () => {
  let panel: Node;

  const render = () => {
    h.cursor = 0;
    h.pair = [];
    return panel.type(panel.props);
  };
  const press = (label: string) => {
    const button = elements(render()).find(e => e.type === "button" && text(e).includes(label));
    if (!button) throw new Error(`no button "${label}" on: ${text(render())}`);
    button.props.onClick();
  };

  beforeEach(() => {
    vi.useFakeTimers();
    h.toast.error.mockClear();
    h.toast.success.mockClear();
    h.state = [];
    h.cursor = 0;
    const found = elements(Devices()).find(e => e.type?.name === "BLEScanPanel");
    if (!found) throw new Error("no scan panel on the page");
    panel = found;
    h.state = [];

    press("Scan for Devices");
    vi.advanceTimersByTime(5000);
    press("HEALTH-KEY ULTRA #7B1C");
    vi.advanceTimersByTime(2000);
  });

  afterEach(() => vi.useRealTimers());

  it("shows the pairing step while the request runs", () => {
    expect(text(render())).toContain("Pairing…");
  });

  it("returns to the device list when pairing fails", () => {
    render();
    h.pair[0].onError(new Error("Database not available"));
    expect(h.toast.error).toHaveBeenCalledWith("Database not available");
    expect(text(render())).not.toContain("Pairing…");
    expect(text(render())).toContain("3 devices found");
  });

  it("can pair again after a failure", () => {
    render();
    h.pair[0].onError(new Error("Database not available"));
    press("HEALTH-KEY ULTRA #7B1C");
    expect(text(render())).toContain("Pairing…");
  });

  it("still reports a successful pairing", () => {
    render();
    h.pair[0].onSuccess({ deviceType: "HEALTH-KEY ULTRA" });
    expect(text(render())).toContain("Paired & Streaming");
  });
});
