import { beforeEach, describe, expect, it, vi } from "vitest";
import type { TrpcContext } from "./_core/context";
import * as db from "./db";
import { appRouter } from "./routers";

vi.mock("./db", async (importOriginal) => {
  const actual = await importOriginal<typeof import("./db")>();
  return {
    ...actual,
    createBreathTest: vi.fn(),
    // submit may check device ownership first (see #179).
    getDeviceById: vi.fn(async (id: number, userId: number) => ({ id, userId })),
  };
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

describe("breathTest.submit result", () => {
  beforeEach(() => vi.clearAllMocks());

  it.each([{ bacValue: 0.12 }, { bacValue: 0 }, { vocPpm: 900 }])("rejects %j without a result", async (reading) => {
    await expect(caller().breathTest.submit({ deviceId: 1, ...reading })).rejects.toMatchObject({ code: "BAD_REQUEST" });
    expect(db.createBreathTest).not.toHaveBeenCalled();
  });

  it("stores the result it is given", async () => {
    await caller().breathTest.submit({ deviceId: 1, bacValue: 0.12, result: "Alert" });
    expect(db.createBreathTest).toHaveBeenCalledWith(expect.objectContaining({ bacValue: 0.12, result: "Alert" }));
  });
});
