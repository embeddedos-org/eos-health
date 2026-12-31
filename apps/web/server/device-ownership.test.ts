import { beforeEach, describe, expect, it, vi } from "vitest";
import type { TrpcContext } from "./_core/context";

// Mock only the storage boundary: the router logic under test is real.
vi.mock("./db", async (importOriginal) => {
  const actual = await importOriginal<typeof import("./db")>();
  return {
    ...actual,
    getDeviceById: vi.fn(),
    createHealthReading: vi.fn(),
    createEcgSession: vi.fn(),
    createBreathTest: vi.fn(),
    createTensSession: vi.fn(),
    createSemgGesture: vi.fn(),
    createVaultFile: vi.fn(),
  };
});

import * as db from "./db";
import { appRouter } from "./routers";

const OWNED_DEVICE = 7;
const OTHER_USERS_DEVICE = 999;

function caller() {
  const ctx: TrpcContext = {
    user: {
      id: 1,
      openId: "owner",
      email: "owner@example.com",
      name: "Owner",
      loginMethod: "manus",
      role: "user",
      createdAt: new Date(),
      updatedAt: new Date(),
      lastSignedIn: new Date(),
    },
    req: { protocol: "https", headers: {} } as TrpcContext["req"],
    res: {} as TrpcContext["res"],
  };
  return appRouter.createCaller(ctx);
}

type Case = {
  name: string;
  insert: keyof typeof db;
  call: (deviceId: number) => Promise<unknown>;
};

const cases: Case[] = [
  { name: "healthData.addReading", insert: "createHealthReading",
    call: (deviceId) => caller().healthData.addReading({ deviceId, heartRate: 70 }) },
  { name: "ecg.saveSession", insert: "createEcgSession",
    call: (deviceId) => caller().ecg.saveSession({ deviceId, durationSeconds: 10 }) },
  { name: "breathTest.submit", insert: "createBreathTest",
    call: (deviceId) => caller().breathTest.submit({ deviceId }) },
  { name: "tens.saveSession", insert: "createTensSession",
    call: (deviceId) => caller().tens.saveSession({ deviceId, durationSeconds: 60 }) },
  { name: "semg.addGesture", insert: "createSemgGesture",
    call: (deviceId) => caller().semg.addGesture({ deviceId, label: "fist" }) },
  { name: "vault.addFile", insert: "createVaultFile",
    call: (deviceId) => caller().vault.addFile({ deviceId, fileName: "ecg.csv" }) },
];

beforeEach(() => {
  vi.clearAllMocks();
  vi.mocked(db.getDeviceById).mockImplementation(async (id: number, userId: number) =>
    id === OWNED_DEVICE && userId === 1
      ? ({ id, userId } as Awaited<ReturnType<typeof db.getDeviceById>>)
      : undefined);
});

describe("create mutations check that the caller owns deviceId", () => {
  for (const c of cases) {
    it(`${c.name} rejects a device the caller does not own and stores nothing`, async () => {
      await expect(c.call(OTHER_USERS_DEVICE)).rejects.toMatchObject({ code: "NOT_FOUND" });
      expect(db.getDeviceById).toHaveBeenCalledWith(OTHER_USERS_DEVICE, 1);
      expect(db[c.insert]).not.toHaveBeenCalled();
    });

    it(`${c.name} stores the row for the caller's own device`, async () => {
      await expect(c.call(OWNED_DEVICE)).resolves.toEqual({ success: true });
      expect(db[c.insert]).toHaveBeenCalledTimes(1);
      expect(vi.mocked(db[c.insert] as (...a: unknown[]) => unknown).mock.calls[0][0])
        .toMatchObject({ deviceId: OWNED_DEVICE, userId: 1 });
    });
  }
});
