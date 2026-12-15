# eos-health: Dependency graph

- Status: Proposed
- Last verified against: main at c258468
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

## Build and runtime dependencies

### Firmware and host tests

| Dependency | Version and where it is pinned | Used by |
| --- | --- | --- |
| CMake | Minimum 3.20 in every `CMakeLists.txt` (for example [`firmware/build-system/CMakeLists.txt`](../../firmware/build-system/CMakeLists.txt)); CI installs the Ubuntu 22.04 package without a version pin ([`.github/workflows/firmware-test.yml`](../../.github/workflows/firmware-test.yml)) | All C trees |
| gcc, g++, Ninja | Ubuntu 22.04 packages, not version-pinned ([`.github/workflows/firmware-test.yml`](../../.github/workflows/firmware-test.yml)) | Host unit tests |
| Unity test framework | Vendored, version 2.6.3 (`UNITY_VERSION_*` in [`firmware/health-band-neuro/tests/unity/unity.h`](../../firmware/health-band-neuro/tests/unity/unity.h) and [`devices/health-band-neuro/firmware/tests/unity/unity.h`](../../devices/health-band-neuro/firmware/tests/unity/unity.h)) | HEALTH-BAND Neuro host tests |
| arm-none-eabi GCC | Unversioned in [`firmware/build-system/CMakeLists.txt`](../../firmware/build-system/CMakeLists.txt); "13.2" in [`devices/health-ring/firmware/ebuild.config`](../../devices/health-ring/firmware/ebuild.config) and [`firmware/shared/README.md`](../../firmware/shared/README.md); unpinned Ubuntu package in the CI `firmware-elf-gap` job | Firmware targets |
| Nordic nRF5 SDK | "17.1.0" named in an error message and cache description; taken from `NRF5_SDK_PATH`, no digest ([`firmware/build-system/CMakeLists.txt`](../../firmware/build-system/CMakeLists.txt)) | nRF5 firmware build |
| Nordic SoftDevice | `s140` "7.3.0" set per device in [`firmware/build-system/CMakeLists.txt`](../../firmware/build-system/CMakeLists.txt) | nRF5 firmware build |
| Zephyr RTOS | "3.6" in [`devices/health-ring/firmware/ebuild.config`](../../devices/health-ring/firmware/ebuild.config), [`devices/health-lab/firmware/ebuild.config`](../../devices/health-lab/firmware/ebuild.config) and [`firmware/shared/README.md`](../../firmware/shared/README.md); "3.5" in a comment in [`devices/health-band-neuro/firmware/CMakeLists.txt`](../../devices/health-band-neuro/firmware/CMakeLists.txt); no `west.yml` | Sketches, shared modules, ztest suites |

### Web app and SDKs

| Dependency | Version and where it is pinned | Used by |
| --- | --- | --- |
| pnpm | `pnpm@10.4.1` with integrity hash in `packageManager` of [`apps/web/package.json`](../../apps/web/package.json) | Web app |
| Web app packages (React ^19.2.1, tRPC ^11.6.0, Express ^4.21.2, drizzle-orm ^0.44.5, mysql2 ^3.15.0, ws ^8.21.0, zod ^4.1.12, Vite ^7.1.7, Vitest ^2.1.4, TypeScript 5.9.3) | Ranges in [`apps/web/package.json`](../../apps/web/package.json); resolved versions in [`apps/web/pnpm-lock.yaml`](../../apps/web/pnpm-lock.yaml) | Web app |
| MySQL | Not pinned; reached through `DATABASE_URL` ([`apps/web/drizzle.config.ts`](../../apps/web/drizzle.config.ts)) | Web app |
| Manus OAuth and forge APIs | Not pinned; reached through `OAUTH_SERVER_URL` and `BUILT_IN_FORGE_API_URL` read in [`apps/web/server/_core/env.ts`](../../apps/web/server/_core/env.ts) | Web app authentication, storage and optional services |
| Python SDK | `requests>=2.28.0`, Python `>=3.9` in [`api/sdks/python/setup.py`](../../api/sdks/python/setup.py) | Python client |
| JavaScript SDK | Dev-only ranges (TypeScript ^5.0.0, tsup ^8.0.0, Vitest ^1.0.0) in [`api/sdks/javascript/package.json`](../../api/sdks/javascript/package.json); no lock file | JavaScript client |
| Swift SDK | No `Package.swift` in [`api/sdks/swift/`](../../api/sdks/swift) | Swift client |

### Python engineering tools

| Dependency | Version and where it is pinned | Used by |
| --- | --- | --- |
| Python 3 | Not pinned (README asks for "Python 3") | All scripts |
| numpy, scipy, matplotlib | Not pinned; no requirements file. `install_requires=["numpy","scipy"]` without versions in [`apps/desktop-app/health-band-neuro/setup.py`](../../apps/desktop-app/health-band-neuro/setup.py) | [`simulation/`](../../simulation), [`verification/`](../../verification), [`clinical/analysis/`](../../clinical/analysis), desktop prototypes |
| scikit-learn | Not pinned; imported in [`clinical/analysis/clinical_analysis_pipeline.py`](../../clinical/analysis/clinical_analysis_pipeline.py) | Clinical analysis |
| bleak, pylink | Not pinned; imported lazily in [`prototype/`](../../prototype) scripts (for example [`prototype/ble-commissioning/ble_commissioning.py`](../../prototype/ble-commissioning/ble_commissioning.py), [`prototype/hardware-l3/bringup/eos_bringup.py`](../../prototype/hardware-l3/bringup/eos_bringup.py)) | Bring-up tooling |
| cryptography, imgtool, cbor2 | Not pinned; listed in the docstring of [`firmware/build-system/eos_release.py`](../../firmware/build-system/eos_release.py) | Release script |
| SEGGER J-Link and nRF Command Line Tools | Not pinned; named in [`prototype/bring-up/jlink/flash_all_devices.sh`](../../prototype/bring-up/jlink/flash_all_devices.sh) | Flashing |

### CI actions

| Dependency | Pin | Where |
| --- | --- | --- |
| `actions/checkout` | Commit SHA `3d3c42e5aac5ba805825da76410c181273ba90b1` (v7.0.1) | [`.github/workflows/firmware-test.yml`](../../.github/workflows/firmware-test.yml) |
| `embeddedos-org/.github` `linked-issue-policy.yml` | Commit SHA `9c70a2440f2cfca5551523fc0a18d7e77bf31ab3` | [`.github/workflows/linked-issue.yml`](../../.github/workflows/linked-issue.yml) |
| Runner image | `ubuntu-22.04` | [`.github/workflows/firmware-test.yml`](../../.github/workflows/firmware-test.yml) |

## Organisation repositories consumed and consuming

| Direction | Repository | Relationship today | Target relationship (v10.2.1) |
| --- | --- | --- | --- |
| Consumed | embeddedos-org/.github | Reusable linked-issue policy workflow, pinned by SHA | Also the reusable-workflow-guard and approval gate (EI18; [#101](https://github.com/embeddedos-org/eos-health/issues/101)); release signing under `.github` release rules (ADR-205) |
| Consumed (target) | ePhysicalAI-PCB-Hardware-Designs | None at build time; the README says this repository's ring and patch designs supersede the earlier CAD there | Hardware home; board descriptors derived from it with its board ID (ADR-206; EC03, EC04) |
| Consumed (target) | eFirmware, eBoot | None | OTA, image format and programming (EC09, EC16; adoption map) |
| Consumed (target) | eSec | None | OTA trust path (architecture ownership table names "OTA via eFirmware, eBoot and eSec") |
| Consumed (target) | ebuild | None. The `ebuild.config` files and `simulation/ebuild/eos_ebuild_full_sim.py` use the name but are not read or run by ebuild | Native build orchestration via the EC01 envelope and EC05 plan, if the device firmware is built through ebuild (ADR-202) |
| Consuming | None found | No organisation repository is known to depend on eos-health at c258468 | embeddedos-stack may select a domain package only after it meets the gate floor (`architecture.md` §11) |

## Dependency diagram

Current state; dashed edges are targets from the adoption map.

```mermaid
flowchart LR
  EH["eos-health"]
  subgraph External["External"]
    ZEP["Zephyr RTOS 3.5 or 3.6 (unpinned)"]
    NRF["nRF5 SDK 17.1.0 (path only)"]
    GCC["arm-none-eabi-gcc"]
    UNITY["Unity 2.6.3 (vendored)"]
    NPM["npm packages (pnpm-lock.yaml)"]
    PY["numpy, scipy, matplotlib, bleak (unpinned)"]
    MANUS["Manus OAuth and forge"]
    MYSQL["MySQL"]
  end
  subgraph Org["embeddedos-org"]
    GH[".github (linked-issue policy)"]
    PCB["ePhysicalAI-PCB-Hardware-Designs"]
    EFW["eFirmware"]
    EBOOT["eBoot"]
    ESEC["eSec"]
  end
  EH --> ZEP
  EH --> NRF
  EH --> GCC
  EH --> UNITY
  EH --> NPM
  EH --> PY
  EH --> MANUS
  EH --> MYSQL
  EH --> GH
  EH -. "target (ADR-206)" .-> PCB
  EH -. "target (EC09, EC16)" .-> EFW
  EH -. "target (EC09, EC16)" .-> EBOOT
  EH -. "target (OTA trust)" .-> ESEC
```

## Licence notes

- The repository licence is MIT ([`LICENSE`](../../LICENSE)).
- The README notes that some design documents mention CERN-OHL-S v2 for hardware but that no separate hardware licence file exists, so MIT applies ([`README.md`](../../README.md), section "License"). [`PRODUCT_MATURITY_ROADMAP.md`](../../PRODUCT_MATURITY_ROADMAP.md) still lists "KiCad + CERN OHL" for hardware.
- Vendored Unity carries `SPDX-License-Identifier: MIT` in its headers.
- Licences of external SDKs (nRF5 SDK, SoftDevice, Zephyr) and of npm and Python packages are not recorded in the repository; there is no SBOM.

## Current state

- C host tests depend only on a stock compiler, CMake and vendored Unity, which is why they run in CI.
- Device firmware depends on an external SDK and RTOS that the repository names inconsistently (nRF5 SDK in the build system, Zephyr in the sketches and shared modules; Zephyr 3.5 and 3.6 in different files).
- The web app has a lock file; the Python tooling and the JavaScript SDK do not.
- No organisation runtime component is consumed.

## Target state (v10.2.1)

- Each released artifact declares its dependency and licence range with a single version source and an SBOM (EC07; `architecture.md` §11 maturity table, Beta row).
- Toolchain and SDK versions are pinned in one place per target so that an independent clean rebuild is possible (`architecture.md` §11, recurring drills, EI12 is the org item for drills).
- Hardware, OTA and programming dependencies point at the organisation homes (ADR-206; EC09, EC16).

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| Firmware build system and sketches disagree on the platform: nRF5 SDK 17.1.0 build versus Zephyr includes, and Zephyr 3.5 versus 3.6 | [`firmware/build-system/CMakeLists.txt`](../../firmware/build-system/CMakeLists.txt); `firmware/health-ring/src/main/main.c`; [`devices/health-band-neuro/firmware/CMakeLists.txt`](../../devices/health-band-neuro/firmware/CMakeLists.txt); [`devices/health-ring/firmware/ebuild.config`](../../devices/health-ring/firmware/ebuild.config) | [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117) |
| Python tooling has no pinned dependency manifest, so verification, simulation and clinical-analysis results cannot be reproduced with known versions | No `requirements*.txt` or `pyproject.toml` in the repository; unpinned `install_requires` in [`apps/desktop-app/health-band-neuro/setup.py`](../../apps/desktop-app/health-band-neuro/setup.py) | [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117) |
| `ebuild.config` files and the "eBuild" simulation script are not ebuild inputs or runs; there is no EC01 envelope or ebuild `build.yaml` | [`devices/health-ring/firmware/ebuild.config`](../../devices/health-ring/firmware/ebuild.config); [`simulation/ebuild/eos_ebuild_full_sim.py`](../../simulation/ebuild/eos_ebuild_full_sim.py) (standalone numpy script) | [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117) |
| No SBOM or recorded licences for external SDKs and packages | No SBOM file; [`LICENSE`](../../LICENSE) covers the repository only | [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117) |
