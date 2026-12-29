/**
 * Gesture Trainer: one sample recording at a time.
 *
 * There is no DOM in this test setup, so the page is called as a plain
 * function. React's state and ref hooks are replaced by stand-ins that keep
 * their values in arrays, and the UI components by their names.
 */
import * as React from "react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

const h = vi.hoisted(() => ({
  state: [] as unknown[],
  cursor: 0,
  gestures: [{ id: 7, label: "Fist", sampleCount: 10, accuracy: 0.64 }] as any[],
  updateMutate: vi.fn(),
  toast: { success: vi.fn(), error: vi.fn() },
}));

vi.mock("react", async (original) => ({
  ...(await original<typeof import("react")>()),
  useEffect: () => {},
  useRef: (initial: unknown) => ({ current: initial }),
  useState: (initial: unknown) => {
    const i = h.cursor++;
    if (!(i in h.state)) h.state[i] = initial;
    const set = (next: any) => {
      h.state[i] = typeof next === "function" ? next(h.state[i]) : next;
    };
    return [h.state[i], set];
  },
}));

vi.mock("@/lib/trpc", () => ({
  trpc: {
    devices: {
      list: { useQuery: () => ({ data: [{ id: 3, deviceType: "HEALTH-BAND Neuro", isConnected: true }] }) },
    },
    semg: {
      getGestures: { useQuery: () => ({ data: h.gestures, refetch: vi.fn() }) },
      addGesture: { useMutation: () => ({ mutate: vi.fn(), isPending: false }) },
      // mutateAsync too, so the test still holds if #421 (mutateAsync) lands.
      updateGesture: { useMutation: () => ({ mutate: h.updateMutate, mutateAsync: h.updateMutate }) },
      deleteGesture: { useMutation: () => ({ mutate: vi.fn() }) },
    },
  },
}));
vi.mock("sonner", () => ({ toast: h.toast }));
vi.mock("lucide-react", () => ({
  Brain: "i", CheckCircle: "i", Mic: "i", Plus: "i", Trash2: "i", Zap: "i",
}));

import GestureTrainer from "../client/src/pages/GestureTrainer";

// The test setup compiles JSX to React.createElement() calls.
vi.stubGlobal("React", React);

type Node = { type: any; props: any };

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

// useState order in the page: trainState, trainProgress, selectedId, newLabel, showAdd
const recordButton = () => {
  h.cursor = 0;
  const button = elements(GestureTrainer()).find(
    e => e.type === "button" && /Record Samples|Recording…/.test(text(e)),
  );
  if (!button) throw new Error("no record button on the page");
  return button;
};
const click = (button: Node) => button.props.onClick({ stopPropagation: () => {} });

describe("Gesture Trainer, recording samples", () => {
  beforeEach(() => {
    vi.useFakeTimers();
    h.state = [];
    h.updateMutate.mockClear();
    h.toast.success.mockClear();
  });
  afterEach(() => vi.useRealTimers());

  it("records samples for a gesture", async () => {
    click(recordButton());
    expect(h.state[0]).toBe("recording");
    await vi.runAllTimersAsync();
    expect(h.updateMutate).toHaveBeenCalledTimes(1);
    expect(h.updateMutate).toHaveBeenCalledWith(expect.objectContaining({ id: 7, sampleCount: 20 }));
    expect(h.state[0]).toBe("idle");
  });

  it("does not start a second recording while one is running", async () => {
    h.state = ["recording", 48, 7];
    const button = recordButton();
    expect(button.props.disabled).toBe(false); // the user can click it
    click(button);
    expect(h.state[1]).toBe(48); // progress not reset by a second loop
    await vi.runAllTimersAsync();
    expect(h.updateMutate).not.toHaveBeenCalled();
  });

  it("does not start a recording while the last one is still shown as done", async () => {
    h.state = ["done", 100, 7];
    const button = recordButton();
    expect(button.props.disabled).toBe(false);
    click(button);
    expect(h.state[0]).toBe("done");
    await vi.runAllTimersAsync();
    expect(h.updateMutate).not.toHaveBeenCalled();
  });
});
