import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';

const read = name => readFileSync(new URL(`../${name}`, import.meta.url), 'utf8');

test('the SOS button does not claim to have contacted anyone', () => {
  const html = read('health-band-neuro/index.html');
  const handler = html.slice(html.indexOf("getElementById('btnEmergency')"));
  const [, message] = handler.match(/alert\('([^']*)'\)/);
  assert.doesNotMatch(message, /contacting|sharing/i);
  assert.match(message, /cannot contact emergency services/);
  assert.match(message, /call your local emergency number/i);
});
