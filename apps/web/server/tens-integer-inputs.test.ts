import { beforeEach, describe, expect, it, vi } from "vitest";
import type { TrpcContext } from "./_core/context";
import * as db from "./db";
import { appRouter } from "./routers";

vi.mock("./db", async (importOriginal) => {
  const actual = await importOriginal<typeof import("./db")>();
  return {
    ...actual,
    createTensSession: vi.fn(),
    // saveSession may check device ownership first (see #179).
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

// tens_sessions.pulseWidthUs, frequencyHz and durationSeconds are int columns.
describe("tens.saveSession numeric inputs", () => {
  beforeEach(() => vi.clearAllMocks());

  it.each([
    ["a negative duration", { durationSeconds: -60 }],
    ["a fractional duration", { durationSeconds: 90.5 }],
    ["a fractional frequency", { frequencyHz: 80.5 }],
    ["a fractional pulse width", { pulseWidthUs: 200.5 }],
  ])("rejects %s", async (_case, extra) => {
    await expect(caller().tens.saveSession({ deviceId: 1, ...extra }))
      .rejects.toMatchObject({ code: "BAD_REQUEST" });
    expect(db.createTensSession).not.toHaveBeenCalled();
  });

  it("accepts whole numbers, including a zero duration and a fractional amplitude", async () => {
    await caller().tens.saveSession({
      deviceId: 1, durationSeconds: 0, frequencyHz: 80, pulseWidthUs: 200, amplitudeMa: 12.5,
    });
    expect(db.createTensSession).toHaveBeenCalledTimes(1);
  });
});
