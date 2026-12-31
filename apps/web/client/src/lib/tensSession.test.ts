import { describe, expect, it } from "vitest";
import { advanceTensTimer, buildTensSessionSave } from "./tensSession";

describe("advanceTensTimer", () => {
  it("counts up one second at a time", () => {
    expect(advanceTensTimer(0, 600)).toEqual({ elapsed: 1, completed: false });
    expect(advanceTensTimer(598, 600)).toEqual({ elapsed: 599, completed: false });
  });

  it("completes on the last second and reports the full duration, not 0", () => {
    // The page used to reset elapsed to 0 here, so a completed session had
    // nothing left to save.
    expect(advanceTensTimer(599, 600)).toEqual({ elapsed: 600, completed: true });
  });

  it("never runs past the session length", () => {
    expect(advanceTensTimer(600, 600)).toEqual({ elapsed: 600, completed: true });
  });
});

describe("buildTensSessionSave", () => {
  const settings = { pulseWidthUs: 250, frequencyHz: 4, amplitudeMa: 12 };

  it("saves a completed session with its full duration", () => {
    const { elapsed } = advanceTensTimer(1199, 1200);
    expect(buildTensSessionSave({ deviceId: 7, elapsedSeconds: elapsed, ...settings }))
      .toEqual({ deviceId: 7, durationSeconds: 1200, ...settings });
  });

  it("saves a session stopped early with the time delivered", () => {
    expect(buildTensSessionSave({ deviceId: 7, elapsedSeconds: 95, ...settings }))
      .toMatchObject({ durationSeconds: 95 });
  });

  it("saves nothing when no time was delivered", () => {
    expect(buildTensSessionSave({ deviceId: 7, elapsedSeconds: 0, ...settings })).toBeNull();
  });

  it("saves nothing, rather than using device 1, when no band is paired", () => {
    expect(buildTensSessionSave({ deviceId: undefined, elapsedSeconds: 95, ...settings })).toBeNull();
  });
});
