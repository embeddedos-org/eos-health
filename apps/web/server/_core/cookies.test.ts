import { describe, expect, it } from "vitest";
import type { Request } from "express";
import { getSessionCookieOptions } from "./cookies";

function request(protocol: string, headers: Record<string, string> = {}) {
  return { protocol, headers } as unknown as Request;
}

describe("getSessionCookieOptions", () => {
  it("uses SameSite=None with Secure over HTTPS", () => {
    expect(getSessionCookieOptions(request("https"))).toMatchObject({
      sameSite: "none",
      secure: true,
    });
  });

  it("treats x-forwarded-proto https as secure", () => {
    expect(
      getSessionCookieOptions(request("http", { "x-forwarded-proto": "https" }))
    ).toMatchObject({ sameSite: "none", secure: true });
  });

  it("never pairs SameSite=None with an insecure cookie over plain HTTP", () => {
    // Browsers reject SameSite=None without Secure, which drops the session.
    const options = getSessionCookieOptions(request("http"));
    expect(options.secure).toBe(false);
    expect(options.sameSite).toBe("lax");
  });
});
