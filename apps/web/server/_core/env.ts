// HS256 needs a key of at least 256 bits (RFC 7518 section 3.2).
export const MIN_SESSION_SECRET_BYTES = 32;

// Throws unless the session secret is set and long enough. Called at server
// startup, so a missing or short JWT_SECRET stops the process before it serves
// any request, rather than signing sessions with a weak or empty key.
export function assertSessionSecret(secret: string = process.env.JWT_SECRET ?? ""): void {
  const bytes = new TextEncoder().encode(secret).length;
  if (bytes < MIN_SESSION_SECRET_BYTES) {
    throw new Error(
      `JWT_SECRET must be set to at least ${MIN_SESSION_SECRET_BYTES} bytes ` +
        `(found ${bytes}). Session cookies are signed with it.`
    );
  }
}

export const ENV = {
  appId: process.env.VITE_APP_ID ?? "",
  cookieSecret: process.env.JWT_SECRET ?? "",
  databaseUrl: process.env.DATABASE_URL ?? "",
  oAuthServerUrl: process.env.OAUTH_SERVER_URL ?? "",
  ownerOpenId: process.env.OWNER_OPEN_ID ?? "",
  isProduction: process.env.NODE_ENV === "production",
  forgeApiUrl: process.env.BUILT_IN_FORGE_API_URL ?? "",
  forgeApiKey: process.env.BUILT_IN_FORGE_API_KEY ?? "",
};
