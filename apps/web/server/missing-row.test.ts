import { afterAll, beforeAll, describe, expect, it, vi } from "vitest";
import type { TrpcContext } from "./_core/context";

let affectedRows = 0;
vi.mock("drizzle-orm/mysql2", () => {
  const where = async () => [{ affectedRows }, undefined];
  return { drizzle: () => ({ update: () => ({ set: () => ({ where }) }), delete: () => ({ where }) }) };
});

import { appRouter } from "./routers";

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

type Caller = ReturnType<typeof caller>;
const mutations: [string, (c: Caller) => Promise<unknown>][] = [
  ["devices.update", (c) => c.devices.update({ id: 9, name: "Band" })],
  ["devices.delete", (c) => c.devices.delete({ id: 9 })],
  ["semg.updateGesture", (c) => c.semg.updateGesture({ id: 9, isActive: false })],
  ["semg.deleteGesture", (c) => c.semg.deleteGesture({ id: 9 })],
  ["vault.deleteFile", (c) => c.vault.deleteFile({ id: 9 })],
];

describe("update and delete by id", () => {
  beforeAll(() => vi.stubEnv("DATABASE_URL", "mysql://unused"));
  afterAll(() => vi.unstubAllEnvs());

  it.each(mutations)("%s reports NOT_FOUND when no row matches", async (_name, run) => {
    affectedRows = 0;
    await expect(run(caller())).rejects.toMatchObject({ code: "NOT_FOUND" });
  });

  it.each(mutations)("%s succeeds when the row matches", async (_name, run) => {
    affectedRows = 1;
    await expect(run(caller())).resolves.toEqual({ success: true });
  });
});
