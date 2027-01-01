/**
 * The Data Vault page: its message when the file list is empty.
 *
 * There is no DOM in this test setup, so the page is called as a plain
 * function. React's state and ref hooks are replaced by stand-ins that keep
 * their values in arrays, and the UI components by their names.
 */
import * as React from "react";
import { beforeEach, describe, expect, it, vi } from "vitest";

const h = vi.hoisted(() => ({
  state: [] as unknown[],
  cursor: 0,
  files: [] as any[],
  queries: [] as any[],
}));

vi.mock("react", async (original) => ({
  ...(await original<typeof import("react")>()),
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
      list: { useQuery: () => ({ data: [{ id: 1, name: "Key" }, { id: 2, name: "Band" }] }) },
    },
    vault: {
      getFiles: {
        useQuery: (input: any) => {
          h.queries.push(input);
          return { data: h.files, isLoading: false, refetch: vi.fn() };
        },
      },
      deleteFile: { useMutation: () => ({ mutate: vi.fn() }) },
      addFile: { useMutation: () => ({ mutate: vi.fn() }) },
    },
  },
}));
vi.mock("sonner", () => ({ toast: { success: vi.fn(), error: vi.fn() } }));
vi.mock("lucide-react", () => ({
  Activity: "i", Brain: "i", FileArchive: "i", FileText: "i", FlaskConical: "i",
  HardDrive: "i", Heart: "i", Search: "i", Trash2: "i", Upload: "i",
}));

import DataVault from "../client/src/pages/DataVault";

// The test setup compiles JSX to React.createElement() calls.
vi.stubGlobal("React", React);

function text(node: any): string {
  if (Array.isArray(node)) return node.map(text).join("");
  if (typeof node === "string" || typeof node === "number") return String(node);
  return node?.props ? text(node.props.children) : "";
}

// useState order in the page: filterDevice, filterType, search
const render = () => {
  h.cursor = 0;
  return text(DataVault());
};

describe("Data Vault, empty list", () => {
  beforeEach(() => {
    h.state = [];
    h.files = [];
    h.queries = [];
  });

  it("says the vault is empty when nothing is filtered and there are no files", () => {
    expect(render()).toContain("Vault is empty");
  });

  it("says no file matches when the device filter hides every file", () => {
    h.state = ["2"]; // filterDevice: a device that holds no files
    const page = render();
    expect(h.queries.at(-1)).toEqual({ deviceId: 2 });
    expect(page).toContain("No files match your filters");
    expect(page).not.toContain("Vault is empty");
  });
});
