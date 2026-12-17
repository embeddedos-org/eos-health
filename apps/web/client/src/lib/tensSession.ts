/*
 * TENS session timing and save rules, kept free of React so they can be
 * tested directly (see tensSession.test.ts).
 */

/** One timer tick. Elapsed never passes the session length. */
export function advanceTensTimer(elapsed: number, duration: number): {
  elapsed: number;
  completed: boolean;
} {
  const next = Math.min(elapsed + 1, duration);
  return { elapsed: next, completed: next >= duration };
}

export type TensSessionSave = {
  deviceId: number;
  pulseWidthUs: number;
  frequencyHz: number;
  amplitudeMa: number;
  durationSeconds: number;
};

/**
 * What to store when a session ends, or null when nothing should be stored:
 * no time was delivered, or no HEALTH-BAND Neuro is paired. The page used to
 * fall back to device 1, which files the session under whoever owns it.
 */
export function buildTensSessionSave(args: {
  deviceId: number | undefined;
  elapsedSeconds: number;
  pulseWidthUs: number;
  frequencyHz: number;
  amplitudeMa: number;
}): TensSessionSave | null {
  if (args.elapsedSeconds <= 0 || args.deviceId === undefined) return null;
  return {
    deviceId: args.deviceId,
    pulseWidthUs: args.pulseWidthUs,
    frequencyHz: args.frequencyHz,
    amplitudeMa: args.amplitudeMa,
    durationSeconds: args.elapsedSeconds,
  };
}
