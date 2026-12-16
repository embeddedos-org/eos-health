# eos-health: Security architecture

- Status: Proposed
- Last verified against: main at c258468
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

This file describes assets, trust boundaries, controls that exist and controls the design requires. Open security findings are tracked through private security advisories (backlog item EI15); this document does not describe them.

## Assets

| Asset | Where it exists in the design | Present in the repository today |
| --- | --- | --- |
| Health and physiological data (vital signs, ECG, biomarker estimates, gesture and stimulation sessions) | Device data buffer and BLE packets; web app database; REST API resources | Data structures and schemas only. The README forbids committing patient or participant data ([`README.md`](../../README.md), "Contributing"); web data comes from a simulator ([`apps/web/server/simulation.ts`](../../apps/web/server/simulation.ts)) |
| Physical output: electrical stimulation (HEALTH-BAND Neuro TENS) | Device controller and output stage | Controller code in [`firmware/health-band-neuro/algorithms/tens_controller.c`](../../firmware/health-band-neuro/algorithms/tens_controller.c); output stage and board layer not in the repository |
| Device identity and provisioning record (serial, device type, calibration, OTA verification public key) | Device flash | Structure in [`firmware/shared/provisioning/provisioning.h`](../../firmware/shared/provisioning/provisioning.h) |
| Firmware images and update packages | Release output and OTA transfer | Produced only by the local release script ([`firmware/build-system/eos_release.py`](../../firmware/build-system/eos_release.py)); no release exists |
| Release signing keys | Release signer | Not in the repository; key file patterns are excluded by [`.gitignore`](../../.gitignore) |
| Calibration and factory records | Bench and factory stations | Created at run time by [`prototype/hardware-l3/calibration/factory_calibration.py`](../../prototype/hardware-l3/calibration/factory_calibration.py) and [`prototype/hardware-l3/bringup/eos_bringup.py`](../../prototype/hardware-l3/bringup/eos_bringup.py) |
| User accounts and sessions | Web app | Users table with role in [`apps/web/drizzle/schema.ts`](../../apps/web/drizzle/schema.ts); OAuth callback in [`apps/web/server/_core/oauth.ts`](../../apps/web/server/_core/oauth.ts) |
| Service configuration and credentials | Web app runtime environment | Read from the environment in [`apps/web/server/_core/env.ts`](../../apps/web/server/_core/env.ts); `.env` files excluded by [`.gitignore`](../../.gitignore) |
| API access tokens | REST API clients | OAuth 2.0 and bearer schemes declared in [`api/openapi/eos-health-api.yaml`](../../api/openapi/eos-health-api.yaml) |
| Source, CI configuration and evidence | Repository and GitHub Actions | [`.github/workflows/`](../../.github/workflows), reports in the repository root |

## Trust boundaries and zones

Zones are the ADR-207 trust zones Z0 to Z6 as the glossary defines them. The design does not place L10 domain packages or their cloud services in a zone (end-to-end flow finding 28; EI30), so the mapping below is proposed. The reference runtime picture is `diagrams/06-runtime.mmd` (device subgraph D: sensor S, controller C, protection LIM, actuator ACT, receiver checks RX, observation OBS) and the authorisation picture is `diagrams/04-hardware-authorization.mmd`.

| Zone | eos-health element (subsystem number in [COMPONENT-DESIGN.md](COMPONENT-DESIGN.md#component-table)) | Diagram 06 node | Boundary crossed |
| --- | --- | --- | --- |
| Z0 device controller and protection | Sensing, algorithms, crash recovery, data buffer (6, 8 to 12, 16, 17); TENS controller as output owner (16) | S, C, LIM, ACT, RX, OBS | BLE link to the phone; USB-C for HEALTH-KEY ULTRA; debug probe |
| Z1 trust, policy, audit | None in the repository; the provisioning record holds the OTA verification public key (11) | POL (eos-trustd) | Not applicable today |
| Z2 restricted local services | None; there is no gateway | BRK, EVT, API, DEVD | Not applicable today |
| Z3 apps | Planned mobile hub (24), PWA, desktop and browser-extension prototypes (21 to 23) | No device-side node; the design has no phone tier | BLE to the device; HTTPS to the web service |
| Z4 maintenance, factory and provisioning | OTA manager (7), provisioning (11), factory test (13), bring-up, calibration and J-Link tooling (28) | UPD (eos-updated) | Debug probe and BLE maintenance channel to the device |
| Z5 engineering, CI and offline signing | CI workflows (38), release script (19), verification and simulation tools (26, 27) | Diagram 04 SIGN, PKG | Pull requests into CI; release output to devices |
| Z6 site, fleet and cloud | Web app server, MySQL, object storage, Manus OAuth (20); REST API definition (25) | FLEET | Internet clients to the server; server to external services |

```mermaid
flowchart LR
  subgraph Z0["Z0 device controller"]
    FWD["Sensing and algorithms"]
    TENSZ["TENS controller (output owner)"]
  end
  subgraph Z4["Z4 maintenance and factory"]
    OTAM["OTA manager and provisioning"]
    FACT["Factory test, bring-up, calibration, J-Link"]
  end
  subgraph Z3["Z3 apps (proposed)"]
    HUB["Mobile hub (spec)"]
    PROTO["PWA, desktop, extension prototypes"]
  end
  subgraph Z6["Z6 cloud (proposed)"]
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
  HUB -. "planned TENS command (authority path undefined)" .-> TENSZ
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
- **Web identities.** Users authenticate through Manus OAuth; the app keeps its own `users` table with a `user` or `admin` role; procedures that need a user use `protectedProcedure`, and administrative procedures use `adminProcedure` ([`apps/web/server/_core/trpc.ts`](../../apps/web/server/_core/trpc.ts)).
- **Desktop prototype.** `healthkey_desktop` contains `CryptoEngine`, `BiometricAuth` and `SessionManager` classes ([`apps/desktop-app/health-key-ultra/src/healthkey_desktop/`](../../apps/desktop-app/health-key-ultra/src/healthkey_desktop)).
- **Target (ADR-205).** Drafting, evidence, release signing, factory programming and field installation are separate authorities. Release signing happens under an independent signer policy in `.github` release rules, never inside the build identity; factory programming needs a work order, fixture, operator, exact artifact and target identity; field installation needs an authenticated manifest, compatibility, rollback floor and maintenance mode, executed by eBoot and eFirmware (EC09, EC16).
- **Target (ADR-207 decision 8; EI21).** No repository-local identity authority is used in an EoS profile; identity comes from eSec. Key use is a Z1 function.

## Supply-chain controls

| Control | Present today | Evidence |
| --- | --- | --- |
| Actions pinned by commit SHA | Yes | `actions/checkout@3d3c42e5...` in [`.github/workflows/firmware-test.yml`](../../.github/workflows/firmware-test.yml); reusable workflow pinned in [`.github/workflows/linked-issue.yml`](../../.github/workflows/linked-issue.yml) |
| Least-privilege workflow tokens | Yes | `permissions: contents: read` in `firmware-test.yml`; read-only `contents`, `issues` and `pull-requests` in `linked-issue.yml` |
| Lock file for web dependencies | Yes | [`apps/web/pnpm-lock.yaml`](../../apps/web/pnpm-lock.yaml); `packageManager` with integrity hash in [`apps/web/package.json`](../../apps/web/package.json) |
| Linked-issue policy on pull requests | Yes | [`.github/workflows/linked-issue.yml`](../../.github/workflows/linked-issue.yml); [`.github/PULL_REQUEST_TEMPLATE.md`](../../.github/PULL_REQUEST_TEMPLATE.md) |
| Allowlisted workflow files and approval gate | No | Workflow names are outside the allowlist ([#101](https://github.com/embeddedos-org/eos-health/issues/101)) |
| SBOM generated from a build, provenance and checksummed releases | No | No release lane; the CycloneDX file in [`regulatory/sbom/`](../../regulatory/sbom/CYCLONEDX_SBOM.json) is hand-written (see [DEPENDENCY-GRAPH.md](DEPENDENCY-GRAPH.md#licence-notes)) |
| Pinned Python and firmware toolchains | No | See [DEPENDENCY-GRAPH.md](DEPENDENCY-GRAPH.md#gaps) |

## Controls present today

- Secret and key file patterns (`.env`, `*.pem`, `*.key`, `*.p12`, `*.pfx`) are excluded from version control ([`.gitignore`](../../.gitignore)).
- The README and agent rules forbid committing patient or participant data, credentials, signing keys, build output and downloaded SDKs ([`README.md`](../../README.md), "Contributing"; [`AGENTS.md`](../../AGENTS.md)).
- A secure-engineering standard covers input validation, output escaping, injection, authentication and authorization, secrets and dependencies ([`SECURITY-STANDARDS.md`](../../SECURITY-STANDARDS.md)).
- Role separation for changes: "whoever implements does not approve" ([`CLAUDE.md`](../../CLAUDE.md); [`ORCHESTRATION.md`](../../ORCHESTRATION.md)).
- CI tokens are read-only and actions are SHA-pinned (table above).
- Web procedures that need an authenticated or administrative user are built on the `protectedProcedure` and `adminProcedure` middleware, and procedure inputs are validated with `zod` schemas ([`apps/web/server/_core/trpc.ts`](../../apps/web/server/_core/trpc.ts), [`apps/web/server/routers.ts`](../../apps/web/server/routers.ts)).
- Local output limits in the TENS path, as written: intensity at most 80 mA and duration at most 1800 s before a session starts; electrode impedance between 500 and 5000 ohm; charge per phase at most 50 microcoulombs; ramp up and down; stop command; output disabled and current set to zero at session end ([`firmware/health-band-neuro/src/main/main.c`](../../firmware/health-band-neuro/src/main/main.c), [`firmware/health-band-neuro/algorithms/tens_controller.c`](../../firmware/health-band-neuro/algorithms/tens_controller.c)). Not run on hardware and not tested.
- Hardware watchdog with SoC reset and per-thread progress supervision ([`firmware/shared/crash-recovery/crash_recovery.c`](../../firmware/shared/crash-recovery/crash_recovery.c)); not run on hardware.
- The provisioning signature helper has a Zephyr ztest suite ([`firmware/shared/provisioning/tests/src/test_crypto.c`](../../firmware/shared/provisioning/tests/src/test_crypto.c)).
- Vulnerability reporting follows the organisation's default security policy (`SECURITY.md` in embeddedos-org/.github) and private security advisories; the repository wiki page [`docs/wiki/Security.md`](../wiki/Security.md) points reporters to private advisories.

## Controls the design requires

These are design requirements from the organisation package, stated generically.

1. **Separate authorities (ADR-205).** Release signing, factory programming and field installation are separate from building and evidence, each with its own authorization, and signing keys stay outside CI build identities and agent identities.
2. **Update through the owners (adoption map; EC09, EC16).** Device updates use the eBoot and eFirmware image format and installation transaction, with an authenticated manifest, compatibility checks, a rollback floor, trial boot and recovery.
3. **Local control authority (ADR-207 decision 2; `architecture.md` §5.3).** Any physical output, including electrical stimulation, is owned by the device controller in Z0, which independently checks mode, sensor state, local bounds, epoch and deadline. No network, model, workflow, phone app or cloud path drives an output directly, and fault behaviour is defined per function (register H09, V1021; flow F02, flow F03, flow F09).
4. **Zone separation (ADR-207).** Apps, parsers and third-party code in Z3 get isolated identity and scoped data; Z6 cloud administration inherits no local control access.
5. **Identity from eSec (ADR-207 decision 8; EI21).** Any component that enters an EoS profile delegates identity to eSec.
6. **Evidence classes (`architecture.md` §11).** Public material, customer-private material and sensitive security evidence are kept separate; health records used for feedback are collected with consent (end-to-end stage 12); protected health data is separated per intended use (register V1029).
7. **Supply chain (EI18, EI27; `architecture.md` §11).** CI lanes only in allowlisted workflow files behind the approval gate; releases carry checksums, SBOM and provenance.
8. **Security admission (EI15).** A component with open private security findings cannot enter a profile until they are fixed or owner-accepted.
9. **Claims (EI16).** Security, privacy and regulatory statements cite evidence or are removed.

### Forbidden flows the repository must deny

The flow matrix rows F28 to F34 are default-deny flows (register V1003). Each is a required control for eos-health; none has a negative test in the repository today.

| Flow | Forbidden path | eos-health element it applies to | Required control | Present today |
| --- | --- | --- | --- | --- |
| flow F28 | Z3 any to Z0 output or driver | Phone hub, PWA, desktop and extension prototypes to the TENS output | Deny direct access; a request reaches the controller only through the authorised ingress path; direct-access negative test | Local limits in the TENS path (controls present, above); the authorised ingress path for a phone-paired device is not defined by the design (see Gaps) |
| flow F29 | Z3 any to Z1 key export or audit delete | Apps to the provisioning key material and any audit record | No raw key export and no audit deletion | No Z1 element; the provisioning record holds a verification public key |
| flow F30 | Z2 ordinary or Z3 any to Z4 activation or slot write | Phone app to the OTA slot and image confirm | Slot writes and activation only through the Z4 maintenance role (flow F18, flow F20) | OTA states in [`firmware/shared/ota/ota_manager.h`](../../firmware/shared/ota/ota_manager.h); the path is repository-local and its replacement by eFirmware is tracked in [eos-health#106](https://github.com/embeddedos-org/eos-health/issues/106) |
| flow F31 | Z5 coding agent or CI identity to Z5 production signing key | CI workflows, agent roles and the release script | Self-sign and self-approve attempts rejected | CI jobs have read-only tokens and no signing step; the local release script builds and signs in one run, which ADR-205 separates |
| flow F32 | Z6 cloud or fleet to Z0 actuator | Web app (`tens` router, simulator `setTENS`) to the TENS output | Remote command bypass fails | No code path connects the web app to a device; `tens.saveSession` stores a record and `setTENS` changes simulated state only ([`apps/web/server/routers.ts`](../../apps/web/server/routers.ts), [`apps/web/server/simulation.ts`](../../apps/web/server/simulation.ts)) |
| flow F33 | Z3 model worker to arbitrary network or device node | Sensor-fusion inference hook | Sandbox negative test unless a separate provider contract exists | The inference runtime is absent, so there is no worker to contain today |
| flow F34 | MQTT any topic to Z0 raw actuation | Any future MQTT path | Deny without authenticated ingress checks; broker acknowledgement or retained message is not permission | No MQTT code in the repository |

## Current state

- Assets are mostly designed rather than deployed: no device runs and no release has been signed.
- Repository-level controls exist for CI tokens, action pinning, secret file exclusion, linked-issue policy, role separation and a secure-engineering standard.
- The only physical output has local limits in code; its request path and zone placement are not defined by the design.
- Signing, OTA trust and provisioning are repository-local designs rather than the organisation's eBoot, eFirmware and eSec path.

## Target state (v10.2.1)

- OTA trust, image format and installation follow eBoot, eFirmware and eSec (adoption map; architecture ownership table "OTA via eFirmware, eBoot and eSec").
- Release signing moves to an independent signer in an allowlisted `release.yml` lane (ADR-205; EI18; EI27).
- Each element is placed in a trust zone with documented boundaries and local control authority for physical outputs (ADR-207; EI30).
- Flows F28 to F34 have negative tests for every element they apply to (register V1003).
- EI15 status is recorded at G0 for any component proposed for a profile.

## Gaps

These are design and process gaps. None of them is a security finding.

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| The design does not place L10 domain packages, or a cloud web service inside a domain repository, in the trust-zone model; Z6 is deferred in `architecture.md` §5.3 | [`apps/web/`](../../apps/web); [`api/openapi/eos-health-api.yaml`](../../api/openapi/eos-health-api.yaml); `architecture.md` §5.3 Z6 row "Deferred" | [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117); EI30 ([.github#62](https://github.com/embeddedos-org/.github/issues/62)) |
| The runtime design has no device-phone-cloud topology: flows F05 and F08 to F10 assume a gateway with Z2 units and Z1 decisions, so for a BLE wearable paired only with a phone app the design does not say which zone the phone occupies or which authority issues a request to a physical output, while flow F28 denies Z3 to Z0 output | TENS command path in [`firmware/health-band-neuro/src/main/main.c`](../../firmware/health-band-neuro/src/main/main.c) ("Wait for TENS command from BLE"); [`apps/mobile/PAIRING_FLOW_SPECIFICATION.md`](../../apps/mobile/PAIRING_FLOW_SPECIFICATION.md); `diagrams/06-runtime.mmd`; flow-matrix rows F05, F08 to F10, F28 | tracked in [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117) |
| Signing and update trust are repository-local instead of going through eBoot, eFirmware and eSec | [`firmware/build-system/eos_release.py`](../../firmware/build-system/eos_release.py); [`firmware/shared/ota/ota_manager.h`](../../firmware/shared/ota/ota_manager.h) | [eos-health#106](https://github.com/embeddedos-org/eos-health/issues/106) |
| Identity is repository-local in the web app (Manus OAuth with an app-owned `users` table and role) and in the desktop prototype; EI21 requires identity from eSec in EoS profiles but lists only eOffice, and the design does not say whether domain-package apps outside every profile are exempt | [`apps/web/drizzle/schema.ts`](../../apps/web/drizzle/schema.ts); [`apps/web/server/_core/oauth.ts`](../../apps/web/server/_core/oauth.ts); [`apps/desktop-app/health-key-ultra/src/healthkey_desktop/session.py`](../../apps/desktop-app/health-key-ultra/src/healthkey_desktop/session.py); ADR-207 decision 8 | tracked in [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117) |
| Workflow files outside the allowlist and no approval gate | [`.github/workflows/firmware-test.yml`](../../.github/workflows/firmware-test.yml), [`.github/workflows/linked-issue.yml`](../../.github/workflows/linked-issue.yml) | [#101](https://github.com/embeddedos-org/eos-health/issues/101); EI18 ([.github#58](https://github.com/embeddedos-org/.github/issues/58)) |
| Regulatory and privacy planning documents (HIPAA, NIST CSF, SBOM and threat-model drafts) are not linked to evidence | [`docs/HIPAA_AND_FDA_COMPLIANCE.md`](../HIPAA_AND_FDA_COMPLIANCE.md); [`regulatory/`](../../regulatory) | EI16 ([.github#57](https://github.com/embeddedos-org/.github/issues/57)) |
