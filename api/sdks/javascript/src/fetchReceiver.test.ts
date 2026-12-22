import { afterEach, describe, expect, it, vi } from 'vitest';
import { EosHealthClient } from './client';

// Like a browser's fetch: it refuses to run as a method of another object.
function browserFetch(this: unknown): Promise<Response> {
  if (this !== undefined && this !== globalThis) {
    throw new TypeError("Failed to execute 'fetch' on 'Window': Illegal invocation");
  }
  return Promise.resolve(new Response(JSON.stringify({ devices: [] }), { status: 200 }));
}

describe('fetch receiver', () => {
  afterEach(() => vi.unstubAllGlobals());

  it('calls the global fetch without the client as its receiver', async () => {
    vi.stubGlobal('fetch', browserFetch);
    const client = new EosHealthClient({ accessToken: 't' });
    await expect(client.devices.list()).resolves.toEqual({ devices: [] });
  });

  it('calls a fetch passed in the options the same way', async () => {
    const client = new EosHealthClient({ accessToken: 't', fetch: browserFetch as typeof fetch });
    await expect(client.devices.list()).resolves.toEqual({ devices: [] });
  });
});
