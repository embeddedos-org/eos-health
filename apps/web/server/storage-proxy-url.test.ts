import { describe, expect, it } from "vitest";
import { storageGet } from "./storage";

// What the /manus-storage/* route sees as req.params[0]: the path after the
// prefix, with the query string and fragment cut off, percent-decoded.
function keySeenByProxy(url: string): string {
  const { pathname } = new URL(url, "http://localhost");
  return decodeURIComponent(pathname.replace(/^\/manus-storage\//, ""));
}

describe("storage proxy URLs", () => {
  it.each([
    "reports/ECG #1.pdf",
    "a/b?c.txt",
    "x/100%.csv",
    "plain/file name.txt",
  ])("round-trips %s through the proxy path", async (relKey) => {
    const { key, url } = await storageGet(relKey);
    expect(keySeenByProxy(url)).toBe(key);
  });

  it("leaves a plain key readable", async () => {
    const { url } = await storageGet("vault/7/report.pdf");
    expect(url).toBe("/manus-storage/vault/7/report.pdf");
  });
});
