# eos-health: dependency graph

- Status: Proposed
- Last verified against: `main` at `c258468`
- Organisation design: EoS v10.2.1 (`embeddedos-org/.github`, `docs/ecosystem/`)

## Build and runtime dependencies

| Dependency | Where pinned | Used by |
| --- | --- | --- |
| nRF5 SDK 17.1.0 (expected via `NRF5_SDK_PATH`) | `firmware/build-system/CMakeLists.txt` (expectation only; not vendored) | firmware build |
| Unity (C test framework) | test trees under `firmware/` and `devices/health-band-neuro/firmware/` | host tests |
| Zephyr ztest | `firmware/shared/data-buffer/`, provisioning tests | Zephyr tests |
| Node packages (React, tRPC, Express, others) | `apps/web/package.json`, `apps/web/pnpm-lock.yaml` | web app |
| Python packages | `api/sdks/python/setup.py`; the verification scripts import the standard library | SDK, verification |
| GitHub Actions (pinned commit for checkout) | `.github/workflows/firmware-test.yml` | CI |

Versions in this table are as written in those files. Installed-version checks were
not run for this document.

## Organisation repositories

- Consumed: none in code. Target relations are hardware registration in
  `ePhysicalAI-PCB-Hardware-Designs` and OTA through `eFirmware` and `eBoot`
  (adoption map, eos-health row).
- Consuming: none found in this repository's code.

## Graph

```mermaid
flowchart TB
  eh["eos-health"] --> nrf["nRF5 SDK (expected, not vendored)"]
  eh --> zephyr["Zephyr ztest"]
  eh --> node["Node packages (apps/web lock file)"]
  eh -. "target" .-> pcb["ePhysicalAI-PCB-Hardware-Designs"]
  eh -. "target" .-> efw["eFirmware and eBoot"]
```

## Licence notes

The repository `LICENSE` file governs this repository. Third-party licences were
not reviewed for this document (not verified).

## Current state

As listed above.

## Target state (v10.2.1)

Dependencies on platform repositories become explicit pins under the composition
layer, per ADR-203. No pin exists today.

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| nRF5 SDK is not vendored or pinned to a version the build checks | `firmware/build-system/CMakeLists.txt` expects `NRF5_SDK_PATH` | untracked |
| No composition-layer pin | no reference found in this repository | eos-health#106 |
