import { describe, expect, it } from "vitest";
import {
  ANOMALY_LOG_LIMIT,
  appendAnomalyFrame,
  summarizeSessionAnomalies,
  type AnomalyEntry,
} from "./ecgAnomalies";

/** Feed a sequence of per-second health frames through the episode log. */
function logFrames(frames: Array<string | null>, startTs = 1000): AnomalyEntry[] {
  let log: AnomalyEntry[] = [];
  let previous: string | null = null;
  frames.forEach((anomaly, i) => {
    log = appendAnomalyFrame(log, previous, anomaly, startTs + i * 1000);
    previous = anomaly;
  });
  return log;
}

describe("appendAnomalyFrame", () => {
  it("logs one entry for an episode that spans several frames", () => {
    const log = logFrames([null, "afib", "afib", "afib", "afib", "afib", null]);
    expect(log).toEqual([{ anomaly: "afib", timestamp: 2000 }]);
  });

  it("logs two entries for two episodes of the same type separated by normal frames", () => {
    const log = logFrames(["afib", "afib", null, "afib", "afib"]);
    expect(log.map((e) => e.anomaly)).toEqual(["afib", "afib"]);
  });

  it("logs a change of type as a new episode", () => {
    const log = logFrames(["bradycardia", "tachycardia"]);
    expect(log.map((e) => e.anomaly)).toEqual(["bradycardia", "tachycardia"]);
  });

  it("keeps at most ANOMALY_LOG_LIMIT entries", () => {
    const frames: Array<string | null> = [];
    for (let i = 0; i < ANOMALY_LOG_LIMIT + 10; i++) frames.push("afib", null);
    expect(logFrames(frames)).toHaveLength(ANOMALY_LOG_LIMIT);
  });
});

describe("summarizeSessionAnomalies", () => {
  const log: AnomalyEntry[] = [
    { anomaly: "afib", timestamp: 1_000 },          // before recording
    { anomaly: "tachycardia", timestamp: 9_000 },   // during
  ];

  it("ignores episodes from before the recording started", () => {
    expect(summarizeSessionAnomalies(log, 5_000)).toEqual({
      anomalyCount: 1,
      hasAfib: false,
      hasBradycardia: false,
      hasTachycardia: true,
    });
  });

  it("reports a clean session as clean even after earlier anomalies", () => {
    expect(summarizeSessionAnomalies(log, 10_000)).toEqual({
      anomalyCount: 0,
      hasAfib: false,
      hasBradycardia: false,
      hasTachycardia: false,
    });
  });

  it("excludes an episode logged on the frame the recording started from", () => {
    expect(summarizeSessionAnomalies(log, 9_000).anomalyCount).toBe(0);
  });
});
