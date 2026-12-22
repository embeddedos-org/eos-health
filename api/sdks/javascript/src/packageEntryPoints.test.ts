import { execFileSync } from 'node:child_process';
import { existsSync, mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { basename, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';

const root = fileURLToPath(new URL('..', import.meta.url));
const pkg = JSON.parse(readFileSync(join(root, 'package.json'), 'utf8'));

function paths(entry: unknown): string[] {
  return typeof entry === 'string' ? [entry] : Object.values(entry as object).flatMap(paths);
}

describe('package.json entry points', () => {
  it('name files that the build script produces', () => {
    const out = mkdtempSync(join(tmpdir(), 'eos-sdk-'));
    try {
      // The build script's own flags; only the entry and output folder differ.
      const flags = pkg.scripts.build.replace('tsup src/index.ts', '').trim().split(/\s+/);
      execFileSync(join(root, 'node_modules/.bin/tsup'),
        ['--entry.index', 'src/client.ts', ...flags, '--out-dir', out], { cwd: root, stdio: 'pipe' });
      const named = [pkg.main, pkg.module, pkg.types, ...paths(pkg.exports)];
      expect(named.filter(p => !existsSync(join(out, basename(p))))).toEqual([]);
    } finally {
      rmSync(out, { recursive: true });
    }
  }, 60000);
});
