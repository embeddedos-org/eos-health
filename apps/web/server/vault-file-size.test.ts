import fs from "node:fs";
import path from "node:path";
import { describe, expect, it } from "vitest";
import { vaultFiles } from "../drizzle/schema";

describe("vault_files.fileSizeBytes", () => {
  it("can hold a file larger than 2 GiB", () => {
    expect(vaultFiles.fileSizeBytes.getSQLType()).toBe("bigint");
    expect(vaultFiles.fileSizeBytes.mapFromDriverValue(3_221_225_472 as never)).toBe(3_221_225_472);
  });

  it("has a migration for the column", () => {
    const dir = path.resolve(import.meta.dirname, "../drizzle");
    const sql = fs.readdirSync(dir).filter((f) => f.endsWith(".sql")).map((f) => fs.readFileSync(path.join(dir, f), "utf-8"));
    expect(sql.join("\n")).toContain("ALTER TABLE `vault_files` MODIFY COLUMN `fileSizeBytes` bigint;");
  });
});
