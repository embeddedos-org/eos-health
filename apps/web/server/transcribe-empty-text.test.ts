import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { ENV } from "./_core/env";
import { transcribeAudio } from "./_core/voiceTranscription";

const fetchMock = vi.fn();

function serve(transcription: unknown) {
  fetchMock
    .mockResolvedValueOnce(new Response(new Uint8Array(16), { headers: { "content-type": "audio/webm" } }))
    .mockResolvedValueOnce(new Response(JSON.stringify(transcription)));
}

describe("transcribeAudio response check", () => {
  beforeEach(() => {
    ENV.forgeApiUrl = "https://forge.test";
    ENV.forgeApiKey = "test-key";
    fetchMock.mockReset();
    vi.stubGlobal("fetch", fetchMock);
  });

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("returns an empty transcript for silent audio instead of an error", async () => {
    const silent = { task: "transcribe", language: "english", duration: 3.2, text: "", segments: [] };
    serve(silent);
    expect(await transcribeAudio({ audioUrl: "https://files.test/silence" })).toEqual(silent);
  });

  it("still rejects a response without a text field", async () => {
    serve({ task: "transcribe", language: "english", duration: 3.2, segments: [] });
    expect(await transcribeAudio({ audioUrl: "https://files.test/clip" })).toMatchObject({
      error: "Invalid transcription response",
      code: "SERVICE_ERROR",
    });
  });
});
