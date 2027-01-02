# eos-health: security architecture

- Status: Proposed
- Last verified against: `main` at `c258468`
- Organisation design: EoS v10.2.1 (`embeddedos-org/.github`, `docs/ecosystem/`)

Open security findings are tracked through private advisories (EI15). This file
names no finding and gives no detail of one.

## Assets

- Session secret and API credentials for the web app (`apps/web/server/_core/env.ts`).
- Firmware images and their signatures (`firmware/shared/ota/`).
- Provisioning records (`firmware/shared/provisioning/`).

## Trust boundaries (ADR-207)

```mermaid
flowchart LR
  subgraph device["Device firmware (zone Z0 is inferred, not assigned in the repository)"]
    fw["firmware/shared/"]
  end
  subgraph companion["Companion apps (zone not assigned here: Unknown)"]
    app["apps/ (companion apps)"]
  end
  subgraph service["Web server and API (zone not assigned here: Unknown)"]
    api["apps/web server and api/ (OpenAPI)"]
  end
  fw -- "BLE (planned, no code)" --> app
  app -- "HTTP(S), web app" --> api
```

The diagram uses the ADR-207 zone idea without assigning zones the repository does
not state. Only the app-to-API arrow exists in code; the BLE arrow is planned.

## Controls present today

| Control | Path | Notes |
| --- | --- | --- |
| Session secret length check | `apps/web/server/_core/env.ts` on PR #107 (not yet on `main`) | Fails closed when unset or short |
| Session cookie options | `apps/web/server/_core/cookies.ts` | `httpOnly: true`; `sameSite: "none"`; `secure` set per request |
| Shared firmware constants guard | `firmware/shared/tests` in CI | Test-only |

## Controls the design requires

- Signed firmware images verified before install (ADR-205, EI05 / eBoot). Verification
  code in `firmware/shared/ota/` is not checked against eBoot here.
- Identity and authorization delegated to eSec (ADR-207 clause 8).
- Isolation claims only with MPU, MMU, IOMMU, ACL or equivalent enforcement, plus tests
  (ADR-207 clause 10). No isolation claim is made in this repository.

## Supply chain

- Pinned checkout action commit in `.github/workflows/firmware-test.yml`.
- `apps/web/pnpm-lock.yaml` pins Node packages.
- No SBOM was found in this repository. An SBOM exists under `regulatory/sbom/`
  as a document; its accuracy was not checked here.

## Current state

As listed above.

## Target state (v10.2.1)

Trust zone and identity rules above, applied to this repository's components.

## Gaps that are not security findings

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| SBOM accuracy not checked | `regulatory/sbom/` | untracked |
| Identity delegation not yet applied | no eSec reference in code | EI21 |
