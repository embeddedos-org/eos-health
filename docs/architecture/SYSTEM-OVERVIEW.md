# eos-health: system overview

- Status: Proposed
- Last verified against: `main` at `c258468`
- Organisation design: EoS v10.2.1 (`embeddedos-org/.github`, `docs/ecosystem/`)

## Purpose and scope

A design, firmware and documentation monorepo for four wearable health-monitoring
devices (HEALTH-KEY ULTRA, HEALTH-BAND Neuro, HEALTH-RING, HEALTH-LAB) and their
companion apps ([README.md](../../README.md), first paragraph).

## Out of scope

- Clinical use. The README says no code or design here may be used for diagnosis
  or treatment.
- Certified or cleared medical functions. No submission has been made and no
  certification is held ([README.md](../../README.md#status)).
- Platform code. Runtime, HAL and crypto live in other repositories (see
  [DEPENDENCY-GRAPH.md](DEPENDENCY-GRAPH.md)).

## Context

```mermaid
flowchart LR
  subgraph repo["eos-health (this repository)"]
    dev["devices/ and firmware/"]
    app["apps/ (web, mobile spec, PWA, extension)"]
    api["api/ (OpenAPI, SDKs)"]
    sim["simulation/ and verification/"]
  end
  dev -- "planned BLE / USB-C" --> app
  app --> api
  sim -. "design checks only" .-> dev
  eFirmware["eFirmware (OTA, target)"] -. "target owner" .-> dev
  ePCB["ePhysicalAI-PCB-Hardware-Designs (hardware registry, target)"] -. "target owner" .-> dev
```

Solid arrows describe relations in the code. Dotted arrows are target relations from
the adoption map and are not implemented here.

## Current state

- Hardware: KiCad schematics exist for HEALTH-RING and HEALTH-LAB only. The
  HEALTH-KEY ULTRA and HEALTH-BAND Neuro hardware folders hold design notes and
  placeholders (README.md, "Hardware" row).
- Firmware: not buildable into a device image. `firmware/<device>/src/main/main.c`
  are Zephyr sketches with missing headers. `devices/health-band-neuro/firmware`
  refuses to configure its ELF; CI asserts this (`.github/workflows/firmware-test.yml`,
  job `firmware-elf-gap`).
- Host unit tests run in CI on Ubuntu (`.github/workflows/firmware-test.yml`, job
  `host-tests`, three matrix entries).
- Web app: `apps/web/` (React, tRPC, Express). Device data comes from
  `apps/web/server/simulation.ts`, not from hardware.
- Mobile app: a specification. `apps/mobile/` holds documents; `src/`, `android/`
  and `ios/` have no code.
- API: `api/openapi/eos-health-api.yaml` and SDKs in `api/sdks/` (Python,
  JavaScript, Swift).

## Target state (v10.2.1)

- Hardware is registered in `ePhysicalAI-PCB-Hardware-Designs` (adoption action for
  this repository, adoption map row for eos-health).
- OTA goes through eFirmware and eBoot, not through this repository's own OTA module.
- "Production Ready" and regulatory claims are removed or qualified with evidence
  (EI16; the adoption map names these items, and the audit IDs EH-01 and EH-03 could
  not be found in any source checked here, so they are not cited).
- CI and media hygiene per EI18.

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| Architecture set missing before this change | `docs/architecture/` held only `.gitkeep` | eos-health#106 |
| "Complete" regulatory labels that refer to drafts | `SIMULATION_AND_COMPLIANCE_REPORT.md`, rows at lines 82, 83, 130 | EI16 |
| Hardware not registered in the ePhysicalAI repository | no reference in this repository | ADOPT action (eos-health#106) |
| OTA owned locally, target owner is eFirmware and eBoot | `firmware/shared/ota/` | ADOPT action (eos-health#106) |
