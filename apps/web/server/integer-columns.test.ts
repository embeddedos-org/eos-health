import { beforeEach, describe, expect, it, vi } from "vitest";
import type { TrpcContext } from "./_core/context";
import * as db from "./db";
import { appRouter } from "./routers";

vi.mock("./db", async (importOriginal) => {
  const actual = await importOriginal<typeof import("./db")>();
  return {
    ...actual,
    updateDevice: vi.fn(),
    createHealthReading: vi.fn(),
    createEcgSession: vi.fn(),
    createSemgGesture: vi.fn(),
    updateSemgGesture: vi.fn(),
    // Creates may check device ownership first (see #179).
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

// Every field below is an int column in drizzle/schema.ts.
describe("whole-number inputs for int columns", () => {
  beforeEach(() => vi.clearAllMocks());

  it.each([
    ["devices.update batteryLevel 50.5", () => caller().devices.update({ id: 1, batteryLevel: 50.5 }), db.updateDevice],
    ["healthData.addReading heartRate 72.5", () => caller().healthData.addReading({ deviceId: 1, heartRate: 72.5 }), db.createHealthReading],
    ["healthData.addReading steps 10.5", () => caller().healthData.addReading({ deviceId: 1, steps: 10.5 }), db.createHealthReading],
    ["healthData.addReading steps -5", () => caller().healthData.addReading({ deviceId: 1, steps: -5 }), db.createHealthReading],
    ["healthData.addReading sleepMinutes 30.5", () => caller().healthData.addReading({ deviceId: 1, sleepMinutes: 30.5 }), db.createHealthReading],
    ["ecg.saveSession durationSeconds 12.5", () => caller().ecg.saveSession({ deviceId: 1, durationSeconds: 12.5 }), db.createEcgSession],
    ["ecg.saveSession durationSeconds -1", () => caller().ecg.saveSession({ deviceId: 1, durationSeconds: -1 }), db.createEcgSession],
    ["ecg.saveSession anomalyCount 1.5", () => caller().ecg.saveSession({ deviceId: 1, durationSeconds: 10, anomalyCount: 1.5 }), db.createEcgSession],
    ["semg.addGesture sampleCount 2.5", () => caller().semg.addGesture({ deviceId: 1, label: "fist", sampleCount: 2.5 }), db.createSemgGesture],
    ["semg.updateGesture sampleCount -10", () => caller().semg.updateGesture({ id: 1, sampleCount: -10 }), db.updateSemgGesture],
  ] as const)("rejects %s", async (_case, call, write) => {
    await expect(call()).rejects.toMatchObject({ code: "BAD_REQUEST" });
    expect(write).not.toHaveBeenCalled();
  });

  it("accepts whole numbers and keeps fractional values for float columns", async () => {
    const c = caller();
    await c.devices.update({ id: 1, batteryLevel: 50 });
    await c.healthData.addReading({
      deviceId: 1, heartRate: 72, steps: 0, sleepMinutes: 420, spo2: 97.5, bac: 0.02, temperature: 36.6,
    });
    await c.ecg.saveSession({ deviceId: 1, durationSeconds: 0, anomalyCount: 0 });
    await c.semg.addGesture({ deviceId: 1, label: "fist", sampleCount: 10 });
    await c.semg.updateGesture({ id: 1, sampleCount: 20, accuracy: 87.5 });
    expect(db.updateDevice).toHaveBeenCalledTimes(1);
    expect(db.createHealthReading).toHaveBeenCalledTimes(1);
    expect(db.createEcgSession).toHaveBeenCalledTimes(1);
    expect(db.createSemgGesture).toHaveBeenCalledTimes(1);
    expect(db.updateSemgGesture).toHaveBeenCalledTimes(1);
  });
});
