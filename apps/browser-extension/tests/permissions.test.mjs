import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';

const read = name => readFileSync(new URL(`../health-key-ultra/${name}`, import.meta.url), 'utf8');

test('every chrome API the worker calls has its permission', () => {
  const needsPermission = ['alarms', 'identity', 'notifications', 'storage'];
  const { permissions } = JSON.parse(read('manifest.json'));
  const used = new Set([...read('background.js').matchAll(/chrome\.(\w+)\./g)].map(m => m[1]));
  assert.ok(used.has('alarms'));
  for (const api of needsPermission.filter(name => used.has(name))) {
    assert.ok(permissions.includes(api), `chrome.${api} is used without its permission`);
  }
});
