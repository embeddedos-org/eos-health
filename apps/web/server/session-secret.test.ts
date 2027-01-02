import { describe, expect, it } from "vitest";
import { assertSessionSecret, MIN_SESSION_SECRET_BYTES } from "./_core/env";

describe("assertSessionSecret", () => {
  it("rejects an unset (empty) secret", () => {
    expect(() => assertSessionSecret("")).toThrow(/JWT_SECRET must be set/);
  });

  it("rejects a secret one byte under the minimum", () => {
    expect(() => assertSessionSecret("a".repeat(MIN_SESSION_SECRET_BYTES - 1))).toThrow(
      /at least 32 bytes/
    );
  });

  it("accepts a secret of exactly the minimum length", () => {
    expect(() => assertSessionSecret("a".repeat(MIN_SESSION_SECRET_BYTES))).not.toThrow();
  });

  it("counts UTF-8 bytes, not characters", () => {
    // 16 two-byte characters are 32 bytes, so this passes.
    expect(() => assertSessionSecret("é".repeat(16))).not.toThrow();
    // 16 characters of 1 byte each are 16 bytes, so this fails.
    expect(() => assertSessionSecret("é".repeat(8))).toThrow();
  });

  it("reads JWT_SECRET from the environment by default", () => {
    const previous = process.env.JWT_SECRET;
    try {
      delete process.env.JWT_SECRET;
      expect(() => assertSessionSecret()).toThrow(/JWT_SECRET must be set/);
      process.env.JWT_SECRET = "b".repeat(MIN_SESSION_SECRET_BYTES);
      expect(() => assertSessionSecret()).not.toThrow();
    } finally {
      if (previous === undefined) delete process.env.JWT_SECRET;
      else process.env.JWT_SECRET = previous;
    }
  });
});
