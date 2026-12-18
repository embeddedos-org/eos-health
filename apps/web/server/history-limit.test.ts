import { beforeEach, describe, expect, it, vi } from "vitest";
import type { TrpcContext } from "./_core/context";
import * as db from "./db";
import { appRouter } from "./routers";

vi.mock("./db", async (importOriginal) => {
  const actual = await importOriginal<typeof import("./db")>();
  return {
    ...actual,
    getHealthReadings: vi.fn(async () => []),
    getEcgSessions: vi.fn(async () => []),
    getBreathTests: vi.fn(async () => []),
    getTensSessions: vi.fn(async () => []),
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

// The limit goes straight into SQL LIMIT, which takes a non-negative integer.
const queries = [
  ["healthData.getReadings", (limit: number) => caller().healthData.getReadings({ limit }), () => db.getHealthReadings],
  ["ecg.getSessions", (limit: number) => caller().ecg.getSessions({ limit }), () => db.getEcgSessions],
  ["breathTest.getHistory", (limit: number) => caller().breathTest.getHistory({ limit }), () => db.getBreathTests],
  ["tens.getHistory", (limit: number) => caller().tens.getHistory({ limit }), () => db.getTensSessions],
] as const;

describe("history limit", () => {
  beforeEach(() => vi.clearAllMocks());

  describe.each(queries)("%s", (_name, query, dbFn) => {
    it.each([-1, 0, 2.5])("rejects limit %s before it reaches the database", async (limit) => {
      await expect(query(limit)).rejects.toMatchObject({ code: "BAD_REQUEST" });
      expect(dbFn()).not.toHaveBeenCalled();
    });

    it("passes a positive integer through", async () => {
      await query(10);
      expect(dbFn()).toHaveBeenCalledTimes(1);
    });
  });
});
