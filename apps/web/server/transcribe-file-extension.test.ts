import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { ENV } from "./_core/env";
import { transcribeAudio } from "./_core/voiceTranscription";

const fetchMock = vi.fn();

function uploadedFileName(): string {
  const [, init] = fetchMock.mock.calls[1] as [string, RequestInit];
  const file = (init.body as FormData).get("file") as File;
  return file.name;
}

describe("transcribeAudio upload file name", () => {
  beforeEach(() => {
    ENV.forgeApiUrl = "https://forge.test";
    ENV.forgeApiKey = "test-key";
    fetchMock.mockReset();
    vi.stubGlobal("fetch", fetchMock);
  });

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  function serveAudio(contentType: string) {
    fetchMock
      .mockResolvedValueOnce(
        new Response(new Uint8Array(16), { headers: { "content-type": contentType } }),
      )
      .mockResolvedValueOnce(
        new Response(JSON.stringify({ task: "transcribe", language: "en", duration: 1, text: "hi", segments: [] })),
      );
  }

  it.each([
    ["audio/webm;codecs=opus", "audio.webm"],
    ["audio/mpeg; charset=binary", "audio.mp3"],
    ["AUDIO/WAV", "audio.wav"],
    ["audio/ogg", "audio.ogg"],
  ])("names a %s upload %s", async (contentType, expected) => {
    serveAudio(contentType);
    const result = await transcribeAudio({ audioUrl: "https://files.test/clip" });
    expect(result).toMatchObject({ text: "hi" });
    expect(uploadedFileName()).toBe(expected);
  });
});
