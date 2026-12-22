import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import vm from 'node:vm';

const read = name => readFileSync(new URL(`../${name}`, import.meta.url), 'utf8');

for (const app of ['health-band-neuro', 'health-key-ultra']) {
  test(`${app}: the page script parses`, () => {
    const [, script] = read(`${app}/index.html`).match(/<script>([\s\S]*?)<\/script>/);
    assert.doesNotThrow(() => new vm.Script(script));
  });
}
