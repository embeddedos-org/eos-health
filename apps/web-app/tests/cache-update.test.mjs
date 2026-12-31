import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import vm from 'node:vm';

const read = name => readFileSync(new URL(`../${name}`, import.meta.url), 'utf8');

// Just enough of CacheStorage: match() searches the caches in creation order.
function cacheStorage() {
  const stores = new Map();
  return {
    keys: async () => [...stores.keys()],
    delete: async name => stores.delete(name),
    match: async url => [...stores.values()].find(s => s.has(url))?.get(url),
    put: (name, url, body) => stores.set(name, (stores.get(name) ?? new Map()).set(url, body)),
  };
}

for (const [app, prefix] of [['health-band-neuro', 'healthband-'], ['health-key-ultra', 'healthkey-']]) {
  test(`${app}: a new version replaces the cached page`, async () => {
    const source = read(`${app}/sw.js`);
    const [, current] = source.match(/CACHE = '([^']+)'/);
    const caches = cacheStorage();
    caches.put(`${prefix}v0`, 'page', 'old');
    caches.put(current, 'page', 'new');
    caches.put('another-app-v1', 'other', 'kept');

    const handlers = {};
    vm.runInNewContext(source, {
      caches, fetch: async () => 'network',
      self: { addEventListener: (type, fn) => { handlers[type] = fn; } },
    });
    await new Promise(resolve => {
      if (handlers.activate) handlers.activate({ waitUntil: p => resolve(p) });
      else resolve();
    });
    const answer = await new Promise(resolve =>
      handlers.fetch({ request: 'page', respondWith: p => resolve(p) }));
    assert.equal(answer, 'new');
    assert.equal(await caches.match('other'), 'kept');
  });
}
