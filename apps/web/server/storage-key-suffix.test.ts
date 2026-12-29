import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { ENV } from "./_core/env";
import { storagePut } from "./storage";

const fetchMock = vi.fn();

describe("storagePut key suffix", () => {
  beforeEach(() => {
    ENV.forgeApiUrl = "https://forge.test";
    ENV.forgeApiKey = "test-key";
    fetchMock.mockReset();
    // 1st call: presign; 2nd call: the S3 PUT.
    fetchMock
      .mockResolvedValueOnce(new Response(JSON.stringify({ url: "https://s3.test/put" })))
      .mockResolvedValueOnce(new Response(null, { status: 200 }));
    vi.stubGlobal("fetch", fetchMock);
  });

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("keeps a dotted folder name intact when the file has no extension", async () => {
    const { key } = await storagePut("users/john.doe/avatar", "x");
    expect(key).toMatch(/^users\/john\.doe\/avatar_[0-9a-f]{8}$/);
    const presign = new URL(String(fetchMock.mock.calls[0][0]));
    expect(presign.searchParams.get("path")).toBe(key);
  });

  it("still puts the suffix before the file's own extension", async () => {
    const { key } = await storagePut("firmware/v1.2/image.bin", "x");
    expect(key).toMatch(/^firmware\/v1\.2\/image_[0-9a-f]{8}\.bin$/);
  });
});
