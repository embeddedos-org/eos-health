import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { ENV } from "./_core/env";
import { invokeLLM } from "./_core/llm";

const fetchMock = vi.fn();

function sentPayload() {
  const [, init] = fetchMock.mock.calls[0] as [string, RequestInit];
  return JSON.parse(String(init.body));
}

describe("invokeLLM token limit", () => {
  beforeEach(() => {
    ENV.forgeApiKey = "test-key";
    ENV.forgeApiUrl = "https://forge.test";
    fetchMock.mockReset();
    fetchMock.mockResolvedValue(new Response(JSON.stringify({ choices: [] })));
    vi.stubGlobal("fetch", fetchMock);
  });

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  const messages = [{ role: "user" as const, content: "hi" }];

  it("sends the maxTokens the caller asked for", async () => {
    await invokeLLM({ messages, maxTokens: 256 });
    expect(sentPayload().max_tokens).toBe(256);
  });

  it("sends the snake_case max_tokens the caller asked for", async () => {
    await invokeLLM({ messages, max_tokens: 512 });
    expect(sentPayload().max_tokens).toBe(512);
  });

  it("keeps the 32768 default when no limit is given", async () => {
    await invokeLLM({ messages });
    expect(sentPayload().max_tokens).toBe(32768);
  });
});
