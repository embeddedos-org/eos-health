/*
 * Anomaly bookkeeping for the ECG page, kept free of React so it can be
 * tested directly (see ecgAnomalies.test.ts).
 */

export type AnomalyEntry = { anomaly: string; timestamp: number };

/** How many episodes the live log keeps. */
export const ANOMALY_LOG_LIMIT = 50;

/**
 * Add one health frame to the episode log. An anomaly lasts several frames,
 * so a frame continues the current episode only when the frame immediately
 * before it carried the same anomaly. Comparing with the last logged entry
 * instead merged two separate episodes of the same type into one, because
 * the normal frames between them are not logged.
 */
export function appendAnomalyFrame(
  log: AnomalyEntry[],
  previousFrameAnomaly: string | null,
  anomaly: string | null,
  timestamp: number,
): AnomalyEntry[] {
  if (!anomaly || anomaly === previousFrameAnomaly) return log;
  return [...log.slice(-(ANOMALY_LOG_LIMIT - 1)), { anomaly, timestamp }];
}

/**
 * The anomaly fields of a saved ECG session: only episodes that began after
 * the recording started. `since` must come from the same clock as the
 * entries (the simulation server's frame timestamps), not the browser's.
 */
export function summarizeSessionAnomalies(log: AnomalyEntry[], since: number): {
  anomalyCount: number;
  hasAfib: boolean;
  hasBradycardia: boolean;
  hasTachycardia: boolean;
} {
  const inSession = log.filter((a) => a.timestamp > since);
  const has = (type: string) => inSession.some((a) => a.anomaly === type);
  return {
    anomalyCount: inSession.length,
    hasAfib: has("afib"),
    hasBradycardia: has("bradycardia"),
    hasTachycardia: has("tachycardia"),
  };
}
