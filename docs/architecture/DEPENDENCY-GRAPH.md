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
| Nordic SoftDevice | `s140` "7.3.0" set per device in [`firmware/build-system/CMakeLists.txt`](../../firmware/build-system/CMakeLists.txt); `s140` in the `DEVICES` table of [`firmware/build-system/eos_release.py`](../../firmware/build-system/eos_release.py) | nRF5 firmware build |
| Zephyr RTOS | "3.6" in [`devices/health-ring/firmware/ebuild.config`](../../devices/health-ring/firmware/ebuild.config), [`devices/health-lab/firmware/ebuild.config`](../../devices/health-lab/firmware/ebuild.config) and [`firmware/shared/README.md`](../../firmware/shared/README.md); "3.5" in a comment in [`devices/health-band-neuro/firmware/CMakeLists.txt`](../../devices/health-band-neuro/firmware/CMakeLists.txt); no `west.yml`. [`docs/zephyr-lts-watch.md`](../zephyr-lts-watch.md) records the LTS options (3.7 to July 2029, 4.6 from April 2027) as input to an open platform decision | Sketches, shared modules, ztest suites |
| MCUboot | Not pinned; used through Zephyr's `zephyr/dfu/mcuboot.h` API in [`firmware/shared/ota/ota_manager.c`](../../firmware/shared/ota/ota_manager.c); header layout reproduced by `add_mcuboot_header` in [`firmware/build-system/eos_release.py`](../../firmware/build-system/eos_release.py) | OTA manager, release script |
| TensorFlow Lite Micro | Not present: `extern tflite_run_inference` in [`firmware/shared/health-algorithms/sensor-fusion/sensor_fusion.c`](../../firmware/shared/health-algorithms/sensor-fusion/sensor_fusion.c); `firmware/shared/tflite-runtime/` holds `.gitkeep` | Sensor fusion |

### Web app and SDKs

| Dependency | Version and where it is pinned | Used by |
| --- | --- | --- |
| pnpm | `pnpm@10.4.1` with integrity hash in `packageManager` of [`apps/web/package.json`](../../apps/web/package.json) | Web app |
| Web app runtime packages (React ^19.2.1, @trpc/server ^11.6.0, Express ^4.21.2, drizzle-orm ^0.44.5, mysql2 ^3.15.0, superjson ^1.13.3, wouter ^3.3.5, ws ^8.21.0, zod ^4.1.12) | Ranges in [`apps/web/package.json`](../../apps/web/package.json); resolved versions in [`apps/web/pnpm-lock.yaml`](../../apps/web/pnpm-lock.yaml) | Web app |
| Web app development packages (TypeScript 5.9.3 exact, Vite ^7.1.7, Vitest ^2.1.4, drizzle-kit ^0.31.4) | [`apps/web/package.json`](../../apps/web/package.json) | Build and tests |
| Patched dependency | `wouter@3.7.1` patched by [`apps/web/patches/wouter@3.7.1.patch`](../../apps/web/patches/wouter@3.7.1.patch) (`pnpm.patchedDependencies`) | Client router |
| AWS SDK S3 client and presigner | `^3.693.0` declared in [`apps/web/package.json`](../../apps/web/package.json); not imported by `apps/web/server` or `apps/web/client/src` (storage goes through the forge API in [`apps/web/server/storage.ts`](../../apps/web/server/storage.ts)) | None found |
| MySQL | Not pinned; reached through `DATABASE_URL` ([`apps/web/drizzle.config.ts`](../../apps/web/drizzle.config.ts)) | Web app |
| Manus OAuth and forge APIs | Not pinned; reached through `OAUTH_SERVER_URL` and `BUILT_IN_FORGE_API_URL` read in [`apps/web/server/_core/env.ts`](../../apps/web/server/_core/env.ts) | Authentication, storage, notification and unused template helpers |
| Python SDK | `requests>=2.28.0`, Python `>=3.9` in [`api/sdks/python/setup.py`](../../api/sdks/python/setup.py) | Python client |
| JavaScript SDK | Dev-only ranges (TypeScript ^5.0.0, tsup ^8.0.0, Vitest ^1.0.0) in [`api/sdks/javascript/package.json`](../../api/sdks/javascript/package.json); no lock file | JavaScript client |
| Swift SDK | No `Package.swift` in [`api/sdks/swift/`](../../api/sdks/swift) | Swift client |
| Mobile hub (planned) | React Native 0.74 ([`apps/mobile/HEALTH_HUB_ARCHITECTURE.md`](../../apps/mobile/HEALTH_HUB_ARCHITECTURE.md)), Expo SDK 51+ and `react-native-ble-plx` ([`apps/mobile/README.md`](../../apps/mobile/README.md)), React Native 0.73+ ([`apps/mobile/docs/app_architecture.md`](../../apps/mobile/docs/app_architecture.md)); no manifest | Specification only |

### Python engineering tools

| Dependency | Version and where it is pinned | Used by |
| --- | --- | --- |
| Python 3 | Not pinned (README asks for "Python 3") | All scripts |
| numpy, scipy, matplotlib | Not pinned; no requirements file. `install_requires=["numpy","scipy"]` without versions in [`apps/desktop-app/health-band-neuro/setup.py`](../../apps/desktop-app/health-band-neuro/setup.py) | [`simulation/`](../../simulation), [`verification/`](../../verification), [`clinical/analysis/`](../../clinical/analysis), desktop prototypes |
| scikit-learn | Not pinned; imported in [`clinical/analysis/clinical_analysis_pipeline.py`](../../clinical/analysis/clinical_analysis_pipeline.py) | Clinical analysis |
| bleak, pylink-square, pyserial | Not pinned; imported lazily (for example [`prototype/ble-commissioning/ble_commissioning.py`](../../prototype/ble-commissioning/ble_commissioning.py), [`prototype/hardware-l3/bringup/eos_bringup.py`](../../prototype/hardware-l3/bringup/eos_bringup.py), [`prototype/hardware-l3/calibration/factory_calibration.py`](../../prototype/hardware-l3/calibration/factory_calibration.py)); a missing module switches the script to a simulation or manual-procedure path | Bring-up tooling |
| sqlite3 | Python standard library | Calibration database |
| cryptography, imgtool, cbor2 | Not pinned; listed in the docstring of [`firmware/build-system/eos_release.py`](../../firmware/build-system/eos_release.py) | Release script |
| SEGGER J-Link, nRF Command Line Tools, Nordic PPK II | Not pinned; named in [`prototype/bring-up/jlink/flash_all_devices.sh`](../../prototype/bring-up/jlink/flash_all_devices.sh) and [`prototype/hardware-l3/bringup/eos_bringup.py`](../../prototype/hardware-l3/bringup/eos_bringup.py) | Flashing and current profiling |

### CI actions

| Dependency | Pin | Where |
| --- | --- | --- |
| `actions/checkout` | Commit SHA `3d3c42e5aac5ba805825da76410c181273ba90b1` (v7.0.1) | [`.github/workflows/firmware-test.yml`](../../.github/workflows/firmware-test.yml) |
| `embeddedos-org/.github` `linked-issue-policy.yml` | Commit SHA `9c70a2440f2cfca5551523fc0a18d7e77bf31ab3` (also passed as `policy_ref`) | [`.github/workflows/linked-issue.yml`](../../.github/workflows/linked-issue.yml) |
| Runner image | `ubuntu-22.04` | [`.github/workflows/firmware-test.yml`](../../.github/workflows/firmware-test.yml) |

### Vendored and copied components

| Component | Where | Origin as the files state it |
| --- | --- | --- |
| Unity 2.6.3 (two copies) | `devices/health-band-neuro/firmware/tests/unity/`, `firmware/health-band-neuro/tests/unity/` | ThrowTheSwitch Unity, `SPDX-License-Identifier: MIT` |
| UI component library (53 files) | `apps/web/client/src/components/ui/` | Template components; configuration in [`apps/web/components.json`](../../apps/web/components.json) |
| Manus debug collector | [`apps/web/client/public/__manus__/debug-collector.js`](../../apps/web/client/public/__manus__/debug-collector.js) | Web-app template |
| Template server helpers | `apps/web/server/_core/` (`llm.ts`, `imageGeneration.ts`, `voiceTranscription.ts`, `map.ts`, `dataApi.ts`, `heartbeat.ts`, `sdk.ts`) | Web-app template ([`apps/web/template.json`](../../apps/web/template.json)) |

### Version sources

The repository has no single version source. Version strings found: `EOS_FW_VERSION` 1.0.0 in [`firmware/build-system/CMakeLists.txt`](../../firmware/build-system/CMakeLists.txt); `EOS_FW_VERSION` `0x01000000` in [`firmware/shared/crash-recovery/crash_recovery.h`](../../firmware/shared/crash-recovery/crash_recovery.h); the `--version` argument of `eos_release.py`; `firmwareVersion: "1.1.0"` in the simulator ([`apps/web/server/simulation.ts`](../../apps/web/server/simulation.ts)); 1.0.0 in the OpenAPI file and both SDK manifests; 1.0.0 for the platform in the CycloneDX file. EI35 owns single-version-source consistency.

## Organisation repositories consumed and consuming

| Direction | Repository | Relationship today | Target relationship (v10.2.1) |
| --- | --- | --- | --- |
| Consumed | embeddedos-org/.github | Reusable linked-issue policy workflow, pinned by SHA | Also the reusable-workflow-guard and approval gate (EI18; [#101](https://github.com/embeddedos-org/eos-health/issues/101)); release lane (EI27); release signing under `.github` release rules (ADR-205, OD-11) |
| Consumed (target) | ePhysicalAI-PCB-Hardware-Designs | None at build time; the README says this repository's ring and patch designs supersede the earlier CAD there | Hardware home; board descriptors derived from it with its board ID (ADR-206; EC03, EC04; EI34) |
| Consumed (target) | eFirmware, eBoot | None; OTA uses upstream MCUboot through Zephyr | OTA, image format and programming (EC09, EC16; adoption map; ADR-207 decision 7) |
| Consumed (target) | eSec | None | OTA trust path (architecture ownership table names "OTA via eFirmware, eBoot and eSec"); enrolment (flow F27); identity in any profile (ADR-207 decision 8) |
| Consumed (target) | eos | None; firmware uses Zephyr and the nRF5 SDK directly | HAL, drivers and net, or a stated relation to the L2 to L5 owners (EI31) |
| Consumed (target) | eAI | None | Model admission for any on-device model (EC11; ADR-207 decision 4) |
| Consumed (target) | EoSim | None; HIL is simulated locally in [`prototype/test-runner/run_l3_verification.py`](../../prototype/test-runner/run_l3_verification.py) | Any HIL-through-EoSim plan names an EoSim descriptor, fixture and job (EI31 acceptance); EC06 receipts |
| Consumed (target) | ebuild | None. The `ebuild.config` files and `simulation/ebuild/eos_ebuild_full_sim.py` use the name but are not read or run by ebuild | Native build orchestration via the EC01 envelope and EC05 plan, if the device firmware is built through ebuild (ADR-202) |
| Consuming | None found | No organisation repository is known to depend on eos-health at c258468 | embeddedos-stack may select a domain package only after it meets the gate floor (`architecture.md` §11); release scope per ADR-204 is open under EI31 |

## Dependency diagram

Current state; dashed edges are targets from the adoption map and backlog.

```mermaid
flowchart LR
  EH["eos-health"]
  subgraph External["External"]
    ZEP["Zephyr RTOS 3.5 or 3.6 (unpinned)"]
    MCUB["MCUboot (via Zephyr, unpinned)"]
    NRF["nRF5 SDK 17.1.0 (path only)"]
    GCC["arm-none-eabi-gcc"]
    UNITY["Unity 2.6.3 (vendored x2)"]
    NPM["npm packages (pnpm-lock.yaml)"]
    PY["numpy, scipy, matplotlib, bleak, pylink (unpinned)"]
    MANUS["Manus OAuth and forge"]
    MYSQL["MySQL"]
    JLINK["J-Link and PPK II tools"]
  end
  subgraph Org["embeddedos-org"]
    GH[".github (linked-issue policy)"]
    PCB["ePhysicalAI-PCB-Hardware-Designs"]
    EFW["eFirmware"]
    EBOOT["eBoot"]
    ESEC["eSec"]
    EOS["eos"]
    EAI["eAI"]
    EOSIM["EoSim"]
  end
  EH --> ZEP
  EH --> MCUB
  EH --> NRF
  EH --> GCC
  EH --> UNITY
  EH --> NPM
  EH --> PY
  EH --> MANUS
  EH --> MYSQL
  EH --> JLINK
  EH --> GH
  EH -. "target (ADR-206)" .-> PCB
  EH -. "target (EC09, EC16)" .-> EFW
  EH -. "target (EC09, EC16)" .-> EBOOT
  EH -. "target (OTA trust, enrolment)" .-> ESEC
  EH -. "target (EI31)" .-> EOS
  EH -. "target (EC11)" .-> EAI
  EH -. "target (EI31 HIL, EC06)" .-> EOSIM
```

## Licence notes

- The repository licence is MIT ([`LICENSE`](../../LICENSE)).
- The README notes that some design documents mention CERN-OHL-S v2 for hardware but that no separate hardware licence file exists, so MIT applies ([`README.md`](../../README.md), section "License"). [`PRODUCT_MATURITY_ROADMAP.md`](../../PRODUCT_MATURITY_ROADMAP.md) still lists "KiCad + CERN OHL" for hardware.
- Vendored Unity carries `SPDX-License-Identifier: MIT` in its headers.
- A CycloneDX 1.5 document exists at [`regulatory/sbom/CYCLONEDX_SBOM.json`](../../regulatory/sbom/CYCLONEDX_SBOM.json). It is hand-written (its stated generator `eos-sbom-generator` is not in the repository) and lists 12 components with licences: nRF Connect SDK 2.6.0, Zephyr 3.6.0, MCUboot 2.0.0, Mbed TLS 3.5.0, CMSIS-DSP 1.15.0, STM32 HAL 1.11.0, TensorFlow Lite Micro 2.14.0, React Native 0.73.0, react-native-ble-plx 3.1.0, AWS SDK for JavaScript v3 3.500.0, Express 4.18.2 and Drizzle ORM 0.29.0. Several entries disagree with the build files (nRF5 SDK in the build system, Express `^4.21.2` and drizzle-orm `^0.44.5` in the web manifest), and the npm, Python and SoftDevice dependencies the code uses are not listed. It is therefore not an SBOM of any built artifact.

## Current state

- C host tests depend only on a stock compiler, CMake and vendored Unity, which is why they run in CI.
- Device firmware depends on an external SDK and RTOS that the repository names inconsistently (nRF5 SDK in the build system, Zephyr and MCUboot in the sketches and shared modules; Zephyr 3.5 and 3.6 in different files; nRF Connect SDK in the SBOM document).
- The web app has a lock file; the Python tooling and the JavaScript SDK do not.
- No organisation runtime component is consumed; the only organisation dependency is the SHA-pinned linked-issue policy workflow.

## Target state (v10.2.1)

- Each released artifact declares its dependency and licence range with a single version source and an SBOM generated from the build (EC07; EI27; EI35; register V1023; `architecture.md` §11 maturity table, Beta row).
- Toolchain and SDK versions are pinned in one place per target so that an independent clean rebuild is possible (`architecture.md` §11, recurring drills; EI12 is the org item for drills; register V1006 compares native and ebuild builds).
- Hardware, OTA, programming, model and HIL dependencies point at the organisation homes (ADR-206; EC09, EC16; EC11; EI31).

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| Firmware build system and sketches disagree on the platform: nRF5 SDK 17.1.0 build versus Zephyr includes, and Zephyr 3.5 versus 3.6 | [`firmware/build-system/CMakeLists.txt`](../../firmware/build-system/CMakeLists.txt); `firmware/health-ring/src/main/main.c`; [`devices/health-band-neuro/firmware/CMakeLists.txt`](../../devices/health-band-neuro/firmware/CMakeLists.txt); [`devices/health-ring/firmware/ebuild.config`](../../devices/health-ring/firmware/ebuild.config) | [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117) |
| Python tooling has no pinned dependency manifest, so verification, simulation and clinical-analysis results cannot be reproduced with known versions | No `requirements*.txt` or `pyproject.toml` in the repository; unpinned `install_requires` in [`apps/desktop-app/health-band-neuro/setup.py`](../../apps/desktop-app/health-band-neuro/setup.py) | [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117) |
| `ebuild.config` files and the "eBuild" simulation script are not ebuild inputs or runs; there is no EC01 envelope or ebuild `build.yaml` | [`devices/health-ring/firmware/ebuild.config`](../../devices/health-ring/firmware/ebuild.config); [`simulation/ebuild/eos_ebuild_full_sim.py`](../../simulation/ebuild/eos_ebuild_full_sim.py) (standalone numpy script) | [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117) |
| No SBOM generated from a build and no recorded licences for the SDKs and packages the code uses; hardware licence statements disagree | No build-generated SBOM; [`LICENSE`](../../LICENSE) covers the repository only; [`PRODUCT_MATURITY_ROADMAP.md`](../../PRODUCT_MATURITY_ROADMAP.md) | [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117); EI35 ([eOffice#142](https://github.com/embeddedos-org/eOffice/issues/142)) |
| The committed CycloneDX SBOM is hand-written and its component versions disagree with the manifests | [`regulatory/sbom/CYCLONEDX_SBOM.json`](../../regulatory/sbom/CYCLONEDX_SBOM.json); [`apps/web/package.json`](../../apps/web/package.json) | tracked in [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117) (also listed in [DATA-FLOW.md](DATA-FLOW.md#gaps)) |
| No single version source: at least six independent version strings for the firmware, simulator, API and SDKs | Version sources listed above | EI35 ([eOffice#142](https://github.com/embeddedos-org/eOffice/issues/142)) |
