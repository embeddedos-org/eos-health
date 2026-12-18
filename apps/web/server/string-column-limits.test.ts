import { beforeEach, describe, expect, it, vi } from "vitest";
import type { TrpcContext } from "./_core/context";
import * as db from "./db";
import { appRouter } from "./routers";

vi.mock("./db", async (importOriginal) => {
  const actual = await importOriginal<typeof import("./db")>();
  return {
    ...actual,
    createDevice: vi.fn(),
    updateDevice: vi.fn(),
    createTensSession: vi.fn(),
    // devices and TENS creates may check ownership first (see #179).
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

const pair = (extra: Record<string, string>) =>
  caller().devices.pair({ deviceType: "HEALTH-KEY ULTRA", name: "Key", ...extra });

// Columns: devices.serialNumber varchar(64), devices.firmwareVersion
// varchar(32), tens_sessions.programName varchar(64).
describe("string inputs are limited to their column width", () => {
  beforeEach(() => vi.clearAllMocks());

  it("devices.pair rejects a 65-character serial number", async () => {
    await expect(pair({ serialNumber: "S".repeat(65) })).rejects.toMatchObject({ code: "BAD_REQUEST" });
    expect(db.createDevice).not.toHaveBeenCalled();
  });

  it("devices.pair rejects a 33-character firmware version", async () => {
    await expect(pair({ firmwareVersion: "1".repeat(33) })).rejects.toMatchObject({ code: "BAD_REQUEST" });
    expect(db.createDevice).not.toHaveBeenCalled();
  });

  it("devices.update rejects a 33-character firmware version", async () => {
    await expect(caller().devices.update({ id: 1, firmwareVersion: "1".repeat(33) }))
      .rejects.toMatchObject({ code: "BAD_REQUEST" });
    expect(db.updateDevice).not.toHaveBeenCalled();
  });

  it("tens.saveSession rejects a 65-character program name", async () => {
    await expect(caller().tens.saveSession({ deviceId: 1, programName: "P".repeat(65) }))
      .rejects.toMatchObject({ code: "BAD_REQUEST" });
    expect(db.createTensSession).not.toHaveBeenCalled();
  });

  it("accepts values that fit", async () => {
    await pair({ serialNumber: "S".repeat(64), firmwareVersion: "1".repeat(32) });
    await caller().tens.saveSession({ deviceId: 1, programName: "P".repeat(64) });
    expect(db.createDevice).toHaveBeenCalledTimes(1);
    expect(db.createTensSession).toHaveBeenCalledTimes(1);
  });
});
