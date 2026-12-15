# eos-health: Security architecture

- Status: Proposed
- Last verified against: main at c258468
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

This file describes assets, trust boundaries, controls that exist and controls the design requires. Open security findings are tracked through private security advisories (backlog item EI15); this document does not describe them.

## Assets

| Asset | Where it exists in the design | Present in the repository today |
| --- | --- | --- |
| Health and physiological data (vital signs, ECG, biomarker estimates, gesture and stimulation sessions) | Device data buffer and BLE packets; web app database; REST API resources | Data structures and schemas only. The README forbids committing patient or participant data ([`README.md`](../../README.md), "Contributing"); web data comes from a simulator ([`apps/web/server/simulation.ts`](../../apps/web/server/simulation.ts)) |
| Device identity and provisioning record (serial, device type, calibration, OTA verification public key) | Device flash | Structure in [`firmware/shared/provisioning/provisioning.h`](../../firmware/shared/provisioning/provisioning.h) |
| Firmware images and update packages | Release output and OTA transfer | Produced only by the local release script ([`firmware/build-system/eos_release.py`](../../firmware/build-system/eos_release.py)); no release exists |
| Release signing keys | Release signer | Not in the repository; key file patterns are excluded by [`.gitignore`](../../.gitignore) |
| User accounts and sessions | Web app | Users table in [`apps/web/drizzle/schema.ts`](../../apps/web/drizzle/schema.ts); OAuth callback in [`apps/web/server/_core/oauth.ts`](../../apps/web/server/_core/oauth.ts) |
| Service configuration and credentials | Web app runtime environment | Read from the environment in [`apps/web/server/_core/env.ts`](../../apps/web/server/_core/env.ts); `.env` files excluded by [`.gitignore`](../../.gitignore) |
| API access tokens | REST API clients | OAuth 2.0 and bearer schemes declared in [`api/openapi/eos-health-api.yaml`](../../api/openapi/eos-health-api.yaml) |
| Source, CI configuration and evidence | Repository and GitHub Actions | [`.github/workflows/`](../../.github/workflows), reports in the repository root |

## Trust boundaries and zones

Zones are the ADR-207 trust zones Z0 to Z6 as the glossary defines them. The mapping below is proposed; the design does not yet place L10 domain packages in zones beyond the general rules.

| Zone | eos-health element | Boundary crossed |
| --- | --- | --- |
| Z0 device controller and protection | Wearable firmware: sensing, algorithms and, for HEALTH-BAND Neuro, the TENS stimulation controller ([`firmware/health-band-neuro/algorithms/tens_controller.c`](../../firmware/health-band-neuro/algorithms/tens_controller.c)) | BLE link to the companion app; USB-C for HEALTH-KEY ULTRA |
| Z3 apps | Single Health Hub mobile app (specification only, [`apps/mobile/`](../../apps/mobile)), PWA, desktop and browser-extension prototypes | BLE to the device; HTTPS to the web service |
| Z4 maintenance, factory and provisioning | OTA manager, provisioning, factory test, J-Link flashing ([`firmware/shared/ota/`](../../firmware/shared/ota), [`firmware/shared/provisioning/`](../../firmware/shared/provisioning), [`firmware/shared/factory-test/`](../../firmware/shared/factory-test), [`prototype/bring-up/jlink/`](../../prototype/bring-up/jlink)) | Debug probe and BLE maintenance channel to the device |
| Z5 engineering, CI and offline signing | CI workflows, release script, verification and simulation tools | Pull requests into CI; release output to devices |
| Z6 site, fleet and cloud | Web app server, MySQL, object storage, Manus OAuth, REST API ([`apps/web/`](../../apps/web), [`api/`](../../api)) | Internet clients to the server; server to external services |

```mermaid
flowchart LR
  subgraph Z0["Z0 device controller"]
    FWD["Wearable firmware (sensing, algorithms, stimulation)"]
  end
  subgraph Z4["Z4 maintenance and factory"]
    OTAM["OTA manager and provisioning"]
    FACT["Factory test and J-Link"]
  end
  subgraph Z3["Z3 apps"]
    HUB["Mobile hub (spec)"]
    PROTO["PWA, desktop, extension prototypes"]
  end
  subgraph Z6["Z6 cloud"]
    WEBS["apps/web server"]
    DBS[("MySQL")]
    OBJS[("Object storage")]
    AUTH["Manus OAuth"]
  end
  subgraph Z5["Z5 engineering"]
    CIW["GitHub Actions (read-only token)"]
    RELS["Release script"]
  end
  FWD <-->|"BLE boundary"| HUB
  FACT -->|"debug probe boundary"| FWD
  OTAM --> FWD
  HUB -->|"HTTPS boundary"| WEBS
  PROTO -->|"HTTPS boundary"| WEBS
  WEBS --> DBS
  WEBS --> OBJS
  WEBS --> AUTH
  RELS -. "signed package (target: eFirmware and eBoot)" .-> OTAM
  CIW --> RELS
```

## Identities, keys and signing

- **Today.** The release script computes SHA-256 digests and can attach an Ed25519 signature field to the update manifest ([`firmware/build-system/eos_release.py`](../../firmware/build-system/eos_release.py)). The device side declares a digest and Ed25519 verification interface and stores the verification public key in the provisioning record ([`firmware/shared/ota/ota_manager.h`](../../firmware/shared/ota/ota_manager.h), [`firmware/shared/provisioning/provisioning.h`](../../firmware/shared/provisioning/provisioning.h)). None of this has run on a device, and no release has been signed.
- **Web identities.** Users authenticate through Manus OAuth; server procedures that need a user use `protectedProcedure`, and administrative procedures use `adminProcedure` ([`apps/web/server/_core/trpc.ts`](../../apps/web/server/_core/trpc.ts)).
- **Target (ADR-205).** Drafting, evidence, release signing, factory programming and field installation are separate authorities. Release signing happens under an independent signer policy in `.github` release rules, never inside the build identity; factory programming needs a work order, fixture, operator, exact artifact and target identity; field installation needs an authenticated manifest, compatibility, rollback floor and maintenance mode, executed by eBoot and eFirmware (EC09, EC16).

## Supply-chain controls

| Control | Present today | Evidence |
| --- | --- | --- |
| Actions pinned by commit SHA | Yes | `actions/checkout@3d3c42e5...` in [`.github/workflows/firmware-test.yml`](../../.github/workflows/firmware-test.yml); reusable workflow pinned in [`.github/workflows/linked-issue.yml`](../../.github/workflows/linked-issue.yml) |
| Least-privilege workflow tokens | Yes | `permissions: contents: read` in `firmware-test.yml`; read-only `contents`, `issues` and `pull-requests` in `linked-issue.yml` |
| Lock file for web dependencies | Yes | [`apps/web/pnpm-lock.yaml`](../../apps/web/pnpm-lock.yaml); `packageManager` with integrity hash in [`apps/web/package.json`](../../apps/web/package.json) |
| Linked-issue policy on pull requests | Yes | [`.github/workflows/linked-issue.yml`](../../.github/workflows/linked-issue.yml); [`.github/PULL_REQUEST_TEMPLATE.md`](../../.github/PULL_REQUEST_TEMPLATE.md) |
| Allowlisted workflow files and approval gate | No | Workflow names are outside the allowlist ([#101](https://github.com/embeddedos-org/eos-health/issues/101)) |
| SBOM, provenance and checksummed releases | No | No release lane or SBOM |
| Pinned Python and firmware toolchains | No | See [DEPENDENCY-GRAPH.md](DEPENDENCY-GRAPH.md#gaps) |

## Controls present today

- Secret and key file patterns (`.env`, `*.pem`, `*.key`, `*.p12`, `*.pfx`) are excluded from version control ([`.gitignore`](../../.gitignore)).
- The README forbids committing patient or participant data, credentials, signing keys, build output and downloaded SDKs ([`README.md`](../../README.md), "Contributing").
- A secure-engineering standard covers input validation, output escaping, injection, authentication and authorization, secrets and dependencies ([`SECURITY-STANDARDS.md`](../../SECURITY-STANDARDS.md)).
- CI tokens are read-only and actions are SHA-pinned (table above).
- Web procedures that need an authenticated or administrative user are built on the `protectedProcedure` and `adminProcedure` middleware ([`apps/web/server/_core/trpc.ts`](../../apps/web/server/_core/trpc.ts)).
- The provisioning crypto helpers have a Zephyr ztest suite ([`firmware/shared/provisioning/tests/src/test_crypto.c`](../../firmware/shared/provisioning/tests/src/test_crypto.c)).
- Vulnerability reporting follows the organisation's default security policy (`SECURITY.md` in embeddedos-org/.github) and private security advisories; the repository wiki page [`docs/wiki/Security.md`](../wiki/Security.md) points reporters to private advisories.

## Controls the design requires

These are design requirements from the organisation package, stated generically.

1. **Separate authorities (ADR-205).** Release signing, factory programming and field installation are separate from building and evidence, each with its own authorization, and signing keys stay outside CI build identities and agent identities.
2. **Update through the owners (adoption map; EC09, EC16).** Device updates use the eBoot and eFirmware image format and installation transaction, with an authenticated manifest, compatibility checks, a rollback floor, trial boot and recovery.
3. **Local control authority (ADR-207; `architecture.md` §5.3).** Any physical output, including electrical stimulation, is owned by the device controller in Z0, which independently checks mode, sensor state, local bounds and deadline. No network, model, workflow or cloud path drives an output directly, and fault behaviour is defined per function.
4. **Zone separation (ADR-207).** Apps, parsers and third-party code in Z3 get isolated identity and scoped data; Z6 cloud administration inherits no local control access.
5. **Evidence classes (`architecture.md` §11).** Public material, customer-private material and sensitive security evidence are kept separate; health records used for feedback are collected with consent (end-to-end stage 12).
6. **Supply chain (EI18; `architecture.md` §11).** CI lanes only in allowlisted workflow files behind the approval gate; releases carry checksums, SBOM and provenance.
7. **Security admission (EI15).** A component with open private security findings cannot enter a profile until they are fixed or owner-accepted.
8. **Claims (EI16).** Security, privacy and regulatory statements cite evidence or are removed.

## Current state

- Assets are mostly designed rather than deployed: no device runs and no release has been signed.
- Repository-level controls exist for CI tokens, action pinning, secret file exclusion, linked-issue policy and a secure-engineering standard.
- Signing, OTA trust and provisioning are repository-local designs rather than the organisation's eBoot, eFirmware and eSec path.

## Target state (v10.2.1)

- OTA trust, image format and installation follow eBoot, eFirmware and eSec (adoption map; architecture ownership table "OTA via eFirmware, eBoot and eSec").
- Release signing moves to an independent signer in an allowlisted `release.yml` lane (ADR-205; EI18).
- Each element is placed in a trust zone with documented boundaries and local control authority for physical outputs (ADR-207).
- EI15 status is recorded at G0 for any component proposed for a profile.

## Gaps

These are design and process gaps. None of them is a security finding.

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| The design does not place L10 domain packages, or a cloud web service inside a domain repository, in the trust-zone model; Z6 is deferred in `architecture.md` §5.3 | [`apps/web/`](../../apps/web); [`api/openapi/eos-health-api.yaml`](../../api/openapi/eos-health-api.yaml); `architecture.md` §5.3 Z6 row "Deferred" | [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117) |
| Signing and update trust are repository-local instead of going through eBoot, eFirmware and eSec | [`firmware/build-system/eos_release.py`](../../firmware/build-system/eos_release.py); [`firmware/shared/ota/ota_manager.h`](../../firmware/shared/ota/ota_manager.h) | [eos-health#106](https://github.com/embeddedos-org/eos-health/issues/106) |
| Workflow files outside the allowlist and no approval gate | [`.github/workflows/firmware-test.yml`](../../.github/workflows/firmware-test.yml), [`.github/workflows/linked-issue.yml`](../../.github/workflows/linked-issue.yml) | [#101](https://github.com/embeddedos-org/eos-health/issues/101); EI18 ([.github#58](https://github.com/embeddedos-org/.github/issues/58)) |
| Regulatory and privacy planning documents (HIPAA, NIST CSF, SBOM and threat-model drafts) are not linked to evidence | [`docs/HIPAA_AND_FDA_COMPLIANCE.md`](../HIPAA_AND_FDA_COMPLIANCE.md); [`regulatory/`](../../regulatory) | EI16 ([.github#57](https://github.com/embeddedos-org/.github/issues/57)) |
