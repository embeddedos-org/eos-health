import { beforeAll, describe, expect, it } from "vitest";
import { ENV } from "./_core/env";
import { sdk } from "./_core/sdk";

describe("session token for an OAuth profile without a name", () => {
  beforeAll(() => {
    ENV.appId = "test-app";
    ENV.cookieSecret = "x".repeat(32);
  });

  it("verifies the token it signed with name \"\"", async () => {
    // The OAuth callback signs `name: userInfo.name || ""`.
    const token = await sdk.createSessionToken("user-without-name", { name: "" });
    expect(await sdk.verifySession(token)).toEqual({
      openId: "user-without-name",
      appId: "test-app",
      name: "",
    });
  });

  it("still rejects a token without an openId", async () => {
    const token = await sdk.signSession({ openId: "", appId: "test-app", name: "n" });
    expect(await sdk.verifySession(token)).toBeNull();
  });
});
