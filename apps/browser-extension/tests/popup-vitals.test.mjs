import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import vm from 'node:vm';

const read = name => readFileSync(new URL(`../health-key-ultra/${name}`, import.meta.url), 'utf8');

test('the popup shows no vitals it did not receive', async () => {
  const elements = {};
  for (const [, id, text] of read('popup/popup.html').matchAll(/id="(\w+)"[^>]*>([^<]*)</g)) {
    elements[id] = { style: {}, textContent: text, addEventListener() {} };
  }
  const ready = [];
  const intervals = [];
  vm.runInNewContext(read('popup/popup.js'), {
    document: { getElementById: id => elements[id], querySelectorAll: () => [], addEventListener: (_, fn) => ready.push(fn) },
    chrome: { runtime: { sendMessage: async () => ({ deviceConnected: false }) } },
    setInterval: fn => intervals.push(fn), setTimeout() {},
  });
  await Promise.all(ready.map(fn => fn()));
  intervals.forEach(fn => fn());
  for (const id of ['heartRate', 'spo2', 'steps']) assert.equal(elements[id].textContent, '--');
});
