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

test('connecting without a device does not report one', async () => {
  const { send, stored } = loadWorker();
  const result = await send({ action: 'connectDevice' });
  assert.equal(result.connected, false);
  assert.equal(result.battery, undefined);
  assert.equal(stored.deviceConnected, false);
  assert.equal(stored.lastSync, undefined);
});

test('the popup does not call a failed sync successful', async () => {
  const elements = {};
  const context = vm.createContext({
    document: {
      getElementById: id => (elements[id] ??= { style: {} }),
      querySelectorAll: () => [],
      addEventListener() {},
    },
    chrome: { runtime: { sendMessage: async () => ({ connected: false }) } },
    setInterval() {}, setTimeout() {},
  });
  vm.runInContext(read('popup/popup.js'), context);
  await vm.runInContext('syncDevice()', context);
  assert.doesNotMatch(elements.authResult.textContent, /success/i);
  await vm.runInContext('connectDevice()', context);
  assert.match(elements.authResult.textContent, /could not connect/i);
});
