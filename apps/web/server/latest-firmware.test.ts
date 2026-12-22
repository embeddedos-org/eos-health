import { afterAll, beforeAll, describe, expect, it, vi } from "vitest";

let rows: unknown[] = [];
vi.mock("drizzle-orm/mysql2", () => ({
  drizzle: () => ({
    select: () => ({ from: () => ({ where: () => ({ limit: async () => rows }) }) }),
  }),
}));

import { getLatestFirmware } from "./db";

// React Query rejects undefined as query data; null is a valid "none".
describe("getLatestFirmware", () => {
  beforeAll(() => vi.stubEnv("DATABASE_URL", ""));
  afterAll(() => vi.unstubAllEnvs());

  it("returns null without a database", async () => {
    expect(await getLatestFirmware("HEALTH-KEY ULTRA")).toBeNull();
  });

  it("returns null when no version is marked latest, and the row when one is", async () => {
    vi.stubEnv("DATABASE_URL", "mysql://unused");
    expect(await getLatestFirmware("HEALTH-KEY ULTRA")).toBeNull();

    rows = [{ version: "1.2.0" }];
    expect(await getLatestFirmware("HEALTH-KEY ULTRA")).toEqual({ version: "1.2.0" });
  });
});
