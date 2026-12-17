import { describe, expect, it } from 'vitest';
import { EosHealthClient } from './client';

function clientRecordingUrls() {
  const urls: string[] = [];
  const fakeFetch = (async (input: string) => {
    urls.push(input);
    return new Response(JSON.stringify({}), {
      status: 200,
      headers: { 'Content-Type': 'application/json' },
    });
  }) as unknown as typeof fetch;
  const client = new EosHealthClient({ accessToken: 'test-token', fetch: fakeFetch });
  return { client, query: () => new URL(urls[urls.length - 1]).searchParams };
}

describe('query parameter names follow the OpenAPI contract', () => {
  it('sends the date range and device filter as start_date, end_date, device_id', async () => {
    const { client, query } = clientRecordingUrls();
    await client.heartRate.get({
      startDate: '2026-06-01', endDate: '2026-06-07', deviceId: 'eos_ring_1', limit: 5,
    });
    const q = query();
    expect(q.get('start_date')).toBe('2026-06-01');
    expect(q.get('end_date')).toBe('2026-06-07');
    expect(q.get('device_id')).toBe('eos_ring_1');
    expect(q.get('limit')).toBe('5');
    expect(q.has('startDate')).toBe(false);
    expect(q.has('deviceId')).toBe(false);
  });

  it('sends the include flags as include_waveform, include_alerts, include_semg', async () => {
    const { client, query } = clientRecordingUrls();
    await client.ecg.get({ includeWaveform: true });
    expect(query().get('include_waveform')).toBe('true');
    await client.glucose.get({ includeAlerts: false });
    expect(query().get('include_alerts')).toBe('false');
    await client.activity.workouts({ includeSemg: true });
    expect(query().get('include_semg')).toBe('true');
  });

  it('leaves names that are already snake_case unchanged', async () => {
    const { client, query } = clientRecordingUrls();
    await client.ecg.waveform('rec_1', 'csv');
    expect(query().get('format')).toBe('csv');
    await client.biomarkers.get({ startDate: '2026-06-01', analytes: ['glucose', 'lactate'] });
    expect(query().get('start_date')).toBe('2026-06-01');
    expect(query().get('analytes')).toBe('glucose,lactate');
  });
});
