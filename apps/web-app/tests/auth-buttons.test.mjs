import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import vm from 'node:vm';

const read = name => readFileSync(new URL(`../${name}`, import.meta.url), 'utf8');

const html = read('health-key-ultra/index.html');
const [, script] = html.match(/<script>([\s\S]*?)<\/script>/);

function loadPage() {
  const elements = {};
  for (const [, id] of html.matchAll(/\sid="([\w-]+)"/g)) {
    elements[id] = {
      style: {}, classList: { add() {}, remove() {} }, innerHTML: '', textContent: '',
      getContext: () => new Proxy({}, {
        get: () => () => ({ addColorStop() {} }),
        set: () => true,
      }),
    };
  }
  const context = vm.createContext({
    document: { getElementById: id => elements[id] ?? null },
    navigator: {}, setInterval() {}, setTimeout() {},
  });
  vm.runInContext(script, context);
  return { context, elements };
}

for (const [, method] of html.matchAll(/onclick="authenticate\('(\w+)'\)"/g)) {
  test(`the ${method} button shows a result`, () => {
    const { context, elements } = loadPage();
    vm.runInContext(`authenticate('${method}')`, context);
    assert.notEqual(elements.authMsg.textContent, '');
    assert.match(elements.authHistory.innerHTML, new RegExp(method));
  });
}
