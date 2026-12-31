import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { test } from 'node:test';

const page = new URL('../index.html', import.meta.url);

test('relative links point to files in the repository', () => {
  const links = [...readFileSync(page, 'utf8').matchAll(/href="([^"#]+)"/g)]
    .map(m => m[1]).filter(href => !/^\w+:/.test(href));
  assert.ok(links.length > 0);
  for (const href of links) assert.ok(existsSync(new URL(href, page)), href);
});
