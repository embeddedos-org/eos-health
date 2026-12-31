import { createServer, type Server } from 'node:http';
import type { AddressInfo } from 'node:net';
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { EosHealthClient } from './client';

// A real server, so that fetch's own handling of the abort signal is tested.
let server: Server;
let origin: string;

beforeAll(async () => {
  server = createServer((req, res) => {
    // GET: headers and half a body, then nothing. Others: no answer at all.
    if (req.method === 'GET') {
      res.writeHead(200, { 'Content-Type': 'application/json' });
      res.write('{"webhooks":');
    }
  });
  await new Promise<void>(done => server.listen(0, '127.0.0.1', done));
  origin = `http://127.0.0.1:${(server.address() as AddressInfo).port}`;
});

afterAll(() => {
  server.closeAllConnections();
  server.close();
});

function stalledClient() {
  return new EosHealthClient({
    accessToken: 't',
    timeout: 100,
    fetch: ((url: string, init?: RequestInit) =>
      fetch(origin + new URL(url).pathname, init)) as typeof fetch,
  });
}

describe('timeout option', () => {
  it('aborts a POST the server never answers', async () => {
    await expect(stalledClient().webhooks.create('https://example.test/h', ['device.sync']))
      .rejects.toThrow(/abort/i);
  }, 2000);

  it('aborts a DELETE the server never answers', async () => {
    await expect(stalledClient().webhooks.delete('wh_1')).rejects.toThrow(/abort/i);
  }, 2000);

  it('aborts a GET whose body stalls after the headers', async () => {
    await expect(stalledClient().webhooks.list()).rejects.toThrow(/abort/i);
  }, 2000);
});
