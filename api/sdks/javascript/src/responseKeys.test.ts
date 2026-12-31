import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { EosHealthClient } from './client';

function clientAnswering(body: unknown) {
  return new EosHealthClient({
    accessToken: 't',
    fetch: (async () => new Response(JSON.stringify(body), { status: 200 })) as unknown as typeof fetch,
  });
}

describe('responses match the exported types', () => {
  it('exposes the AFib result of an ECG recording', async () => {
    const { recordings } = await clientAnswering({
      recordings: [{ id: 'ecg_1', afib_detected: true, afib_confidence: 0.97, qrs_duration_ms: 88 }],
    }).ecg.get();
    expect(recordings[0].afibDetected).toBe(true);
    expect(recordings[0].afibConfidence).toBe(0.97);
    expect(recordings[0].qrsDurationMs).toBe(88);
  });

  it('converts nested objects, digits and nulls', async () => {
    const { sessions } = await clientAnswering({
      sessions: [{ total_sleep_min: 420, avg_spo2: 97, stages: { deep_min: 90 } }],
    }).sleep.get();
    expect(sessions[0].totalSleepMin).toBe(420);
    expect(sessions[0].avgSpo2).toBe(97);
    expect(sessions[0].stages.deepMin).toBe(90);
    const { data } = await clientAnswering({ data: [{ hba1c_pct: 5.4, device_id: null }] }).hba1c.get();
    expect(data[0]).toEqual({ hba1cPct: 5.4, deviceId: null });
  });

  it('declares the sleep and activity fields the contract sends', () => {
    const types = readFileSync(new URL('./types.ts', import.meta.url), 'utf8');
    const spec = readFileSync(new URL('../../../openapi/eos-health-api.yaml', import.meta.url), 'utf8');
    const block = spec.slice(spec.indexOf('    SleepResponse:'), spec.indexOf('    WorkoutResponse:'));
    const names = [...block.matchAll(/^ +(\w+): +\{ type/gm)].map(m => m[1]);
    expect(names).toContain('active_min');
    for (const name of names) {
      const camel = name.replace(/_([a-z0-9])/g, (_, c: string) => c.toUpperCase());
      expect(types).toMatch(new RegExp(`\\b${camel}\\??:`));
    }
  });
});
