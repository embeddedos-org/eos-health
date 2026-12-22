/*
 * The dashboard's one-word readings, kept free of React so they can be tested.
 */

export type StatusLabel = { text: string; ok: boolean };

const RHYTHMS: Record<string, string> = {
  afib: "AFib",
  bradycardia: "Bradycardia",
  tachycardia: "Tachycardia",
};

/** Rhythm under the ECG strip. Undefined means no health frame yet. */
export function rhythmStatus(health: { anomaly: string | null } | null): StatusLabel | null {
  if (!health) return null;
  return health.anomaly
    ? { text: RHYTHMS[health.anomaly] ?? health.anomaly, ok: false }
    : { text: "Sinus Rhythm", ok: true };
}

/** Same limits as classifyBAC on the Breath Test page: 0.04 and 0.08. */
export function bacStatus(health: { bac: number } | null): StatusLabel | null {
  if (!health) return null;
  if (health.bac < 0.04) return { text: "Sober", ok: true };
  return { text: health.bac < 0.08 ? "Caution" : "Alert", ok: false };
}
