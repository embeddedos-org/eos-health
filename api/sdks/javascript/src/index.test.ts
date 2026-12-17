import { describe, expect, it } from 'vitest';

describe('package entry point', () => {
  it('loads and exports the client and error classes', async () => {
    // Importing index.ts resolves every module it re-exports, so an export
    // from a file that does not exist fails here rather than in tsup.
    const sdk = await import('./index');
    expect(typeof sdk.EosHealthClient).toBe('function');
    expect(typeof sdk.EosHealthError).toBe('function');
    expect(typeof sdk.AuthenticationError).toBe('function');
    expect(typeof sdk.RateLimitError).toBe('function');
  });
});
