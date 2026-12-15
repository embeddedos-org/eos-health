# eos-health: Component design

- Status: Proposed
- Last verified against: main at c258468
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

## Component table

There is no `CODEOWNERS` file, so no component has a recorded owner. The "Owner" column records that fact; the repository README names one author for the whole repository ([`README.md`](../../README.md), section "Author"). Named owners are open decision OD-7.

| Component | Path | Responsibility (as the code shows it) | Owner |
| --- | --- | --- | --- |
| Device design folders | [`devices/`](../../devices) | Per-device design notes, hardware folders, patent, academic and roadmap material; KiCad schematics for HEALTH-RING and HEALTH-LAB | Not recorded |
| HEALTH-BAND Neuro DSP (devices tree) | [`devices/health-band-neuro/firmware/src/`](../../devices/health-band-neuro/firmware/src) | `eeg_filter.c`, `semg_gesture.c`, `ecg_hrv.c`, `gps_nmea.c`; API in [`devices/health-band-neuro/firmware/include/health_band.h`](../../devices/health-band-neuro/firmware/include/health_band.h); 4 Unity host tests in [`devices/health-band-neuro/firmware/tests/`](../../devices/health-band-neuro/firmware/tests) | Not recorded |
| HEALTH-BAND Neuro algorithms (firmware tree) | [`firmware/health-band-neuro/`](../../firmware/health-band-neuro) | EDA, sEMG and TENS controller algorithms, EEG filter, GPS NMEA, Zephyr sketch `src/main/main.c`; 2 host tests in [`firmware/health-band-neuro/tests/`](../../firmware/health-band-neuro/tests) | Not recorded |
| Per-device firmware sketches | `firmware/health-key-ultra/src/main/main.c`, `firmware/health-ring/src/main/main.c`, `firmware/health-lab/src/main/main.c` | Zephyr application entry points that call the shared modules; they include headers that are not in the repository | Not recorded |
| BLE manager | [`firmware/shared/ble-stack/`](../../firmware/shared/ble-stack) | Advertising, connection state, notifications of ECG, PPG, algorithm results and OTA status | Not recorded |
| OTA manager | [`firmware/shared/ota/`](../../firmware/shared/ota) | Chunked image receive, digest and signature verification interface, confirm and rollback states | Not recorded |
| Power manager | [`firmware/shared/power/`](../../firmware/shared/power) | Power states, battery level and charging status, sensor rate and wake-up control | Not recorded |
| Crash recovery | [`firmware/shared/crash-recovery/`](../../firmware/shared/crash-recovery) | Fault type record, thread watchdog registration and kicks, safe-boot entry, crash log | Not recorded |
| Data buffer | [`firmware/shared/data-buffer/`](../../firmware/shared/data-buffer) | Ring buffer of typed sensor records with a header, overflow flag and sync callback; Zephyr ztest suite | Not recorded |
| Provisioning | [`firmware/shared/provisioning/`](../../firmware/shared/provisioning) | Factory provisioning record (serial, device type, calibration, OTA verification key), GATT write handler, crypto helpers; Zephyr ztest suite | Not recorded |
| Health algorithms | [`firmware/shared/health-algorithms/`](../../firmware/shared/health-algorithms) | ECG, SpO2, blood pressure, glucose, sensor fusion and "advanced" algorithm sources; only `ecg/ecg_algorithm.h` is present as a header | Not recorded |
| Shared constants guard | [`firmware/shared/tests/CMakeLists.txt`](../../firmware/shared/tests/CMakeLists.txt) | Host test that compiles every hexadecimal macro in `firmware/shared` in an expansion context | Not recorded |
| Firmware build and release tooling | [`firmware/build-system/`](../../firmware/build-system) | nRF5 SDK CMake build selecting device and tier; `eos_release.py` builds, adds an image header, signs and packages; `test_eos_release.py` tests it | Not recorded |
| Factory test | [`firmware/shared/factory-test/`](../../firmware/shared/factory-test) | `eos_factory_test.py` station test with a `--demo` mode; production flashing guide | Not recorded |
| Web app | [`apps/web/`](../../apps/web) | React client, Express and tRPC server, Drizzle schema for MySQL, Manus OAuth, WebSocket device simulator | Not recorded |
| API definition and SDKs | [`api/`](../../api) | OpenAPI 3.1 definition, static docs page, JavaScript/TypeScript, Python and Swift clients | Not recorded |
| App prototypes | [`apps/web-app/`](../../apps/web-app), [`apps/desktop-app/`](../../apps/desktop-app), [`apps/browser-extension/`](../../apps/browser-extension) | PWA, Python desktop and browser-extension prototypes | Not recorded |
| Mobile hub specification | [`apps/mobile/`](../../apps/mobile) | Architecture and pairing-flow specifications; no source | Not recorded |
| L1 verification | [`verification/`](../../verification) | Firmware syntax and structure checks, static analysis, hardware and BOM validation, Python re-implementations of algorithms, report writer `run_all_checks.py` | Not recorded |
| Simulations | [`simulation/`](../../simulation) | Python models: ECG front end, PPG and SpO2, power budget, signal integrity, and a five-scenario script under `simulation/ebuild/` | Not recorded |
| Prototype bring-up and L3 runner | [`prototype/`](../../prototype) | J-Link flashing script, BLE commissioning, calibration, environmental logging, bring-up progress, L3 runner with simulation mode | Not recorded |
| Clinical analysis | [`clinical/analysis/`](../../clinical/analysis) | Analysis pipeline with synthetic `--demo` data, plots, Clarke error-grid test | Not recorded |

## Public interfaces

| Interface | Defined in | Consumers in the repository |
| --- | --- | --- |
| Shared firmware C APIs (`ble_*`, `ota_*`, `power_*`, `crash_*`, `data_buffer_*`, `provisioning_*`) | Headers in [`firmware/shared/`](../../firmware/shared) | Per-device sketches; ztest suites |
| BLE algorithm result packet `eos_algo_result_t` | [`firmware/shared/ble-stack/ble_manager.h`](../../firmware/shared/ble-stack/ble_manager.h) | Planned mobile hub ([`apps/mobile/HEALTH_HUB_ARCHITECTURE.md`](../../apps/mobile/HEALTH_HUB_ARCHITECTURE.md)) |
| HEALTH-BAND Neuro DSP API | [`devices/health-band-neuro/firmware/include/health_band.h`](../../devices/health-band-neuro/firmware/include/health_band.h) | Unity host tests |
| tRPC routers (`devices`, `healthData`, `ecg`, `breathTest`, `tens`, `semg`, `vault`, `auth`, `system`) | [`apps/web/server/routers.ts`](../../apps/web/server/routers.ts) | Web client pages in [`apps/web/client/src/pages/`](../../apps/web/client/src/pages) |
| Simulator WebSocket `/api/ws/simulate` with `health`, `ecg` and `status` messages | [`apps/web/server/simulation.ts`](../../apps/web/server/simulation.ts) | Web client |
| REST API (OpenAPI 3.1) | [`api/openapi/eos-health-api.yaml`](../../api/openapi/eos-health-api.yaml) | SDKs in [`api/sdks/`](../../api/sdks); no server in this repository implements these paths |
| Release script CLI (`--device`, `--tier`, `--version`, `--all`, `--sign-only`, `--bin`, `--no-build`) | [`firmware/build-system/eos_release.py`](../../firmware/build-system/eos_release.py) | Maintainers |
| Device build configuration | [`devices/health-ring/firmware/ebuild.config`](../../devices/health-ring/firmware/ebuild.config), [`devices/health-lab/firmware/ebuild.config`](../../devices/health-lab/firmware/ebuild.config) | No consumer in this repository |

## Component diagram

Current state.

```mermaid
flowchart TB
  subgraph Device["Device firmware (not buildable into an image)"]
    MAIN["firmware/health-*/src/main/main.c"]
    BLE["ble-stack"]
    OTA["ota"]
    PWR["power"]
    CRASH["crash-recovery"]
    BUF["data-buffer"]
    PROV["provisioning"]
    ALG["health-algorithms"]
    MAIN --> BLE
    MAIN --> OTA
    MAIN --> PWR
    MAIN --> CRASH
    MAIN --> BUF
    MAIN --> PROV
    MAIN --> ALG
    OTA --> PROV
  end
  subgraph Host["Host-tested code"]
    DSP["devices/health-band-neuro/firmware/src"]
    UNITY["Unity tests (CI)"]
    UNITY --> DSP
  end
  subgraph Tools["Engineering tools"]
    REL["firmware/build-system/eos_release.py"]
    VER["verification/"]
    L3["prototype/test-runner"]
  end
  subgraph Web["apps/web"]
    CLIENT["client (React)"]
    SERVER["server (Express, tRPC)"]
    SIMWS["simulation.ts"]
    DB["drizzle schema (MySQL)"]
    CLIENT --> SERVER
    SIMWS --> CLIENT
    SERVER --> DB
  end
  REL --> MAIN
  VER --> ALG
  L3 --> VER
```

## Extension points

- **New device or tier.** Add a branch in [`firmware/build-system/CMakeLists.txt`](../../firmware/build-system/CMakeLists.txt) (`EOS_DEVICE`, tier cache variables) and an entry in the `DEVICES` table of [`firmware/build-system/eos_release.py`](../../firmware/build-system/eos_release.py).
- **New host test tree.** Add a matrix entry with `source` and `expected_tests` in [`.github/workflows/firmware-test.yml`](../../.github/workflows/firmware-test.yml); the job fails if the test count changes without updating the entry.
- **New sensor record type.** Extend `sensor_type_t` in [`firmware/shared/data-buffer/data_buffer.h`](../../firmware/shared/data-buffer/data_buffer.h).
- **New web feature.** Add tables in [`apps/web/drizzle/schema.ts`](../../apps/web/drizzle/schema.ts), helpers in [`apps/web/server/db.ts`](../../apps/web/server/db.ts) and procedures in [`apps/web/server/routers.ts`](../../apps/web/server/routers.ts) (the template's "build loop" in [`apps/web/README.md`](../../apps/web/README.md)).
- **New L3 suite.** Add an entry to the suite table in [`prototype/test-runner/run_l3_verification.py`](../../prototype/test-runner/run_l3_verification.py).

## Current state

- The shared firmware modules have C sources and headers, but the only target that lists them ([`firmware/build-system/CMakeLists.txt`](../../firmware/build-system/CMakeLists.txt)) stops with a fatal error unless `NRF5_SDK_PATH` is set, and CI does not set it. Their host-side check is the constants guard ([`firmware/shared/tests/CMakeLists.txt`](../../firmware/shared/tests/CMakeLists.txt)).
- [`firmware/shared/README.md`](../../firmware/shared/README.md) lists ten modules, including Sensor Drivers and TFLite Runtime, and names eBuild as the build system; `firmware/shared/sensor-drivers/` and `firmware/shared/tflite-runtime/` hold only `.gitkeep`, and no eBuild invocation exists in the repository.
- The sketches include `spo2_algorithm.h`, `bp_algorithm.h` and `sensor_fusion.h`, which are not in [`firmware/shared/health-algorithms/`](../../firmware/shared/health-algorithms).
- `eeg_filter.c` and `gps_nmea.c` exist in two trees with identical content at c258468: [`devices/health-band-neuro/firmware/src/`](../../devices/health-band-neuro/firmware/src) and [`firmware/health-band-neuro/src/`](../../firmware/health-band-neuro/src), each with its own test tree.
- The web app's device data is generated by the simulator; no component receives data from a device.

## Target state (v10.2.1)

- **Component boundary with eFirmware and eBoot.** The OTA manager, image header and release packaging are replaced by, or become thin adapters to, the eFirmware update agent and the eBoot image format (adoption map; EC09, EC16; ADR-205). eos-health keeps the health-domain logic.
- **Hardware boundary.** Device board facts move to, or are derived from, ePhysicalAI-PCB-Hardware-Designs (ADR-206 decision 1). eos-health keeps device application requirements.
- **Status and error codes.** Runtime components publish stable namespaced status and error codes (EC17; home is open decision OD-4).
- **Owners.** Each component has a named primary owner before G0 (`architecture.md` §11, G0 row; OD-7).

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| The shared firmware README describes modules and a build system that the repository does not contain | [`firmware/shared/README.md`](../../firmware/shared/README.md) module index; `firmware/shared/sensor-drivers/.gitkeep`, `firmware/shared/tflite-runtime/.gitkeep`, `firmware/shared/ebuild/.gitkeep` | EI16 ([.github#57](https://github.com/embeddedos-org/.github/issues/57)) |
| OTA, image header and update manifest are repository-local instead of going through eFirmware and eBoot | [`firmware/shared/ota/ota_manager.h`](../../firmware/shared/ota/ota_manager.h); `add_mcuboot_header` and `create_ota_package` in [`firmware/build-system/eos_release.py`](../../firmware/build-system/eos_release.py) | [eos-health#106](https://github.com/embeddedos-org/eos-health/issues/106) |
| The OpenAPI REST paths are not implemented by any server in the repository; the web server exposes tRPC procedures instead | [`api/openapi/eos-health-api.yaml`](../../api/openapi/eos-health-api.yaml) paths such as `/heart-rate`; [`apps/web/server/routers.ts`](../../apps/web/server/routers.ts) | [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117) (server and OAuth URLs in the spec: [#95](https://github.com/embeddedos-org/eos-health/issues/95)) |
| Duplicate copies of the HEALTH-BAND Neuro EEG filter and GPS NMEA sources, each with its own test tree, and no stated source of truth | `devices/health-band-neuro/firmware/src/eeg/eeg_filter.c` and `firmware/health-band-neuro/src/eeg/eeg_filter.c`; `devices/health-band-neuro/firmware/src/gps/gps_nmea.c` and `firmware/health-band-neuro/src/gps/gps_nmea.c` | [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117) |
| No component owner is recorded | No `CODEOWNERS` file | [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117) |
