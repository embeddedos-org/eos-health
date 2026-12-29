/**
 * The ECG Viewer's Recent Sessions list after a recording is saved.
 *
 * There is no DOM in this test setup, so the page is called as a plain
 * function, with stand-ins for React's hooks, tRPC and the UI components.
 */
import * as React from "react";
import { beforeEach, describe, expect, it, vi } from "vitest";

const h = vi.hoisted(() => ({
  save: [] as any[],
  refetch: vi.fn(),
  toast: { success: vi.fn(), error: vi.fn() },
}));

vi.mock("react", async (original) => ({
  ...(await original<typeof import("react")>()),
  useState: (initial: unknown) => [initial, () => {}],
  useRef: (initial: unknown) => ({ current: initial }),
  useEffect: () => {},
}));
vi.mock("@/lib/trpc", () => ({
  trpc: {
    ecg: {
      getSessions: { useQuery: () => ({ data: [], refetch: h.refetch }) },
      saveSession: {
        useMutation: (options: any) => {
          h.save.push(options);
          return { mutate: vi.fn(), isPending: false };
        },
      },
    },
    devices: { list: { useQuery: () => ({ data: [] }) } },
  },
}));
vi.mock("@/hooks/useSimulation", () => ({
  useSimulation: () => ({ connected: false, health: null, ecgBuffer: [], anomalyLog: [] }),
}));
vi.mock("sonner", () => ({ toast: h.toast }));
vi.mock("@/lib/utils", () => ({ cn: () => "" }));
vi.mock("lucide-react", () => ({
  AlertTriangle: "i", CheckCircle: "i", Clock: "i", Heart: "i", Play: "i", Square: "i",
}));
vi.mock("@/components/ui/button", () => ({ Button: "button" }));

import ECGViewer from "../client/src/pages/ECGViewer";

// The test setup compiles JSX to React.createElement() calls.
vi.stubGlobal("React", React);

describe("ECG Viewer Recent Sessions", () => {
  beforeEach(() => {
    h.save = [];
    h.refetch.mockReset();
    h.toast.success.mockReset();
  });

  it("refreshes the list when a session has been saved", () => {
    ECGViewer();
    expect(h.save).toHaveLength(1);
    expect(h.refetch).not.toHaveBeenCalled();

    h.save[0].onSuccess();

    expect(h.toast.success).toHaveBeenCalledWith("ECG session saved");
    expect(h.refetch).toHaveBeenCalledTimes(1);
  });

  it("does not refresh when the save fails", () => {
    ECGViewer();
    h.save[0].onError({ message: "nope" });
    expect(h.refetch).not.toHaveBeenCalled();
  });
});
