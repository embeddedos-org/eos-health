import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import vm from 'node:vm';

const read = name => readFileSync(new URL(`../health-key-ultra/${name}`, import.meta.url), 'utf8');

const html = read('popup/popup.html');

test('the popup has no inline event handlers', () => {
  assert.deepEqual(html.match(/\son\w+="/g) ?? [], []);
});

test('each button sends its message', async () => {
  const elements = {};
  const element = extra => ({ style: {}, clicks: [], addEventListener(_, fn) { this.clicks.push(fn); }, ...extra });
  for (const [, id] of html.matchAll(/id="(\w+)"/g)) elements[id] = element();
  const authButtons = [...html.matchAll(/class="auth-btn" data-method="(\w+)"/g)]
    .map(m => element({ dataset: { method: m[1] } }));
  const ready = [];
  const sent = [];
  vm.runInNewContext(read('popup/popup.js'), {
    document: {
      getElementById: id => elements[id] ?? null,
      querySelectorAll: () => authButtons,
      addEventListener: (_, fn) => ready.push(fn),
    },
    chrome: { runtime: { sendMessage: async msg => { sent.push(msg); return {}; } } },
    setInterval() {}, setTimeout() {},
  });
  ready.forEach(fn => fn());
  for (const button of [elements.connectBtn, elements.syncBtn, ...authButtons]) {
    sent.length = 0;
    button.clicks.forEach(fn => fn());
    assert.equal(sent.length, 1);
  }
  assert.deepEqual(authButtons.map(b => b.dataset.method), ['fingerprint', 'nfc', 'totp']);
});
