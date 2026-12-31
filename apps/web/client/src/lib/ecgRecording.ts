/*
 * Whether an ECG recording can be stored, kept free of React for testing.
 */

/** Why the recording cannot be saved, or null when it can. */
export function ecgSaveProblem(recordedSeconds: number, hasDevice: boolean): string | null {
  if (recordedSeconds <= 0) return "No ECG signal was received, so nothing was saved";
  if (!hasDevice) return "Pair a device first: this recording was not saved";
  return null;
}
