import { beforeEach, describe, expect, it, vi } from "vitest";
import type { TrpcContext } from "./_core/context";
import * as db from "./db";
import { appRouter } from "./routers";

vi.mock("./db", async (importOriginal) => {
  const actual = await importOriginal<typeof import("./db")>();
  return { ...actual, updateSemgGesture: vi.fn(), createSemgGesture: vi.fn() };
});

function caller() {
  const ctx: TrpcContext = {
    user: {
      id: 1, openId: "u1", email: null, name: "User", loginMethod: "manus", role: "user",
      createdAt: new Date(), updatedAt: new Date(), lastSignedIn: new Date(),
    },
    req: { protocol: "https", headers: {} } as TrpcContext["req"],
    res: {} as TrpcContext["res"],
  };
  return appRouter.createCaller(ctx);
}

describe("semg.updateGesture label", () => {
  beforeEach(() => vi.clearAllMocks());

  it.each([
    ["empty", ""],
    ["65 characters", "a".repeat(65)],
  ])("rejects a %s label, as addGesture does", async (_case, label) => {
    await expect(caller().semg.addGesture({ deviceId: 1, label })).rejects.toMatchObject({
      code: "BAD_REQUEST",
    });
    await expect(caller().semg.updateGesture({ id: 1, label })).rejects.toMatchObject({
      code: "BAD_REQUEST",
    });
    expect(db.updateSemgGesture).not.toHaveBeenCalled();
  });

  it("still accepts a 64-character label and an update without a label", async () => {
    await caller().semg.updateGesture({ id: 1, label: "a".repeat(64) });
    await caller().semg.updateGesture({ id: 1, isActive: false });
    expect(db.updateSemgGesture).toHaveBeenCalledTimes(2);
  });
});
