import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import vm from 'node:vm';

const read = name => readFileSync(new URL(`../health-key-ultra/${name}`, import.meta.url), 'utf8');

// Runs background.js with a stub of the chrome APIs it uses.
function loadWorker() {
  let onMessage;
  const stored = {};
  const event = { addListener() {} };
  const chrome = {
    runtime: { onInstalled: event, onMessage: { addListener: fn => { onMessage = fn; } } },
    storage: { local: { set: values => Object.assign(stored, values), get: (_, cb) => cb(stored) } },
    notifications: { create: () => { stored.notified = true; } },
    alarms: { create() {}, onAlarm: event },
  };
  vm.runInNewContext(read('background.js'), { chrome, console, btoa, Date, Math, JSON });
  return { stored, send: msg => new Promise(resolve => onMessage(msg, {}, resolve)) };
}

for (const method of ['fingerprint', 'nfc', 'totp']) {
  test(`${method} does not report an authentication that did not happen`, async () => {
    const { send, stored } = loadWorker();
    const result = await send({ action: 'authenticate', method });
    assert.equal(result.success, false);
    assert.equal(result.code, undefined);
    assert.equal(stored.lastAuth, undefined);
    assert.equal(stored.notified, undefined);
  });
}

test('generateTOTP returns no made-up code', async () => {
  const result = await loadWorker().send({ action: 'generateTOTP', secret: 'JBSWY3DPEHPK3PXP' });
  assert.equal(result.code, undefined);
});

test('the content script leaves password fields alone', () => {
  const inserted = [];
  const field = { dataset: {}, parentNode: { insertBefore: node => inserted.push(node) } };
  const document = {
    body: {},
    querySelectorAll: () => [field],
    createElement: () => ({ style: {}, addEventListener() {} }),
  };
  class MutationObserver { observe() {} }
  const chrome = { runtime: { onMessage: { addListener() {} } } };
  vm.runInNewContext(read('content.js'), { document, chrome, MutationObserver });
  assert.deepEqual(inserted, []);
});
