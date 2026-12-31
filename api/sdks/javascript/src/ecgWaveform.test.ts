import { describe, expect, it } from 'vitest';
import { EosHealthClient } from './client';
import { AuthenticationError } from './errors';

function clientAnswering(body: BodyInit, status = 200) {
  const calls: { url: string; accept: string | null }[] = [];
  const client = new EosHealthClient({
    accessToken: 't',
    fetch: (async (url: string, init: RequestInit) => {
      calls.push({ url, accept: new Headers(init.headers).get('Accept') });
      return new Response(body, { status });
    }) as unknown as typeof fetch,
  });
  return { client, calls };
}

describe('ecg.waveform formats', () => {
  it('returns csv as text', async () => {
    const { client, calls } = clientAnswering('t,lead_i\n0,12\n');
    await expect(client.ecg.waveform('rec_1', 'csv')).resolves.toBe('t,lead_i\n0,12\n');
    expect(calls[0].url).toMatch(/\/ecg\/rec_1\/waveform\?format=csv$/);
    expect(calls[0].accept).not.toBe('application/json');
  });

  it('returns edf as bytes', async () => {
    const { client } = clientAnswering(new Uint8Array([0x30, 0xff, 0x00]));
    const edf = await client.ecg.waveform('rec_1', 'edf');
    expect([...new Uint8Array(edf)]).toEqual([0x30, 0xff, 0x00]);
  });

  it('still parses json and maps errors', async () => {
    await expect(clientAnswering('{"leads":{}}').client.ecg.waveform('rec_1'))
      .resolves.toEqual({ leads: {} });
    await expect(clientAnswering('{}', 401).client.ecg.waveform('rec_1', 'csv'))
      .rejects.toBeInstanceOf(AuthenticationError);
  });
});
