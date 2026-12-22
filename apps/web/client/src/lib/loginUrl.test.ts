import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { getLoginUrl } from "../const";

beforeEach(() => {
  vi.stubGlobal("window", { location: { origin: "http://localhost:3000" } });
});

afterEach(() => {
  vi.unstubAllEnvs();
  vi.unstubAllGlobals();
});

describe("getLoginUrl", () => {
  it("returns the landing page and names the missing variable", () => {
    vi.stubEnv("VITE_OAUTH_PORTAL_URL", "");
    const log = vi.spyOn(console, "error").mockImplementation(() => {});
    expect(getLoginUrl()).toBe("/");
    expect(log.mock.calls[0][0]).toContain("VITE_OAUTH_PORTAL_URL");
  });

  it("builds the portal URL when it is configured", () => {
    vi.stubEnv("VITE_OAUTH_PORTAL_URL", "https://login.example.com");
    vi.stubEnv("VITE_APP_ID", "app-1");
    const url = new URL(getLoginUrl());
    expect(url.origin + url.pathname).toBe("https://login.example.com/app-auth");
    expect(url.searchParams.get("appId")).toBe("app-1");
    expect(url.searchParams.get("redirectUri")).toBe("http://localhost:3000/api/oauth/callback");
  });
});
