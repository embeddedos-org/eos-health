# eos-health: Component design

- Status: Proposed
- Last verified against: main at c258468
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

## Component table

There is no `CODEOWNERS` file, so no component has a recorded owner. The "Owner" column records that fact; the repository README names one author for the whole repository ([`README.md`](../../README.md), section "Author"). Named owners are open decision OD-7. The "Design home" column says where the [component catalog](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/baseline/component-catalog.md) places the responsibility; "Domain packages" is the only cluster that names eos-health.

| # | Component | Path | Responsibility (as the code shows it) | Design home (catalog cluster) | Owner |
| --- | --- | --- | --- | --- | --- |
| 1 | HEALTH-BAND Neuro design folder | [`devices/health-band-neuro/`](../../devices/health-band-neuro) | Hardware architecture notes, PCB rev-A notes, patent, academic, roadmap and personal portfolio material; firmware DSP tree (row 5) | Domain packages (requirements); Board (hardware repository, ADR-206) | Not recorded |
| 2 | HEALTH-KEY ULTRA design folder | [`devices/health-key-ultra/`](../../devices/health-key-ultra) | Design notes, CAD and EE READMEs, patent material; apart from `firmware/README.md` and the CAD and EE READMEs, the firmware and hardware folders hold only `.gitkeep` | Domain packages; Board (ADR-206) | Not recorded |
| 3 | HEALTH-RING design folder | [`devices/health-ring/`](../../devices/health-ring) | KiCad schematic, `ebuild.config`, patent draft | Domain packages; Board (ADR-206) | Not recorded |
| 4 | HEALTH-LAB design folder | [`devices/health-lab/`](../../devices/health-lab) | KiCad schematic, `ebuild.config`, patent draft | Domain packages; Board (ADR-206) | Not recorded |
| 5 | HEALTH-BAND Neuro DSP library | [`devices/health-band-neuro/firmware/`](../../devices/health-band-neuro/firmware) | EEG filter, ECG HRV, sEMG gesture and GPS NMEA code with 4 Unity host tests; ELF build guarded | Domain packages | Not recorded |
| 6 | BLE manager | [`firmware/shared/ble-stack/`](../../firmware/shared/ble-stack) | Advertising, connection, notifications, store-and-forward into the data buffer | eNet/link (eos/net, eNet) | Not recorded |
| 7 | OTA manager | [`firmware/shared/ota/`](../../firmware/shared/ota) | Chunked image receive into slot 1, digest and signature check, MCUboot test upgrade and confirm | Firmware/OTA/flashing (eFirmware, eBoot) | Not recorded |
| 8 | Power manager | [`firmware/shared/power/`](../../firmware/shared/power) | Power states, PMIC battery and charge reading, sensor rate and wake-up control | BSP/HAL (eos) | Not recorded |
| 9 | Crash recovery | [`firmware/shared/crash-recovery/`](../../firmware/shared/crash-recovery) | Fault record, hardware watchdog, thread progress supervision, safe boot, crash log | Observability (eos, eObserve, eSec) | Not recorded |
| 10 | Data buffer | [`firmware/shared/data-buffer/`](../../firmware/shared/data-buffer) | Flash ring buffer of typed sensor records with sync callback; Zephyr ztest suite | Events and state (eos-eventd, eDB) | Not recorded |
| 11 | Provisioning | [`firmware/shared/provisioning/`](../../firmware/shared/provisioning) | Factory record (serial, device type, calibration, OTA verification key), GATT write handler, signature helper; Zephyr ztest suite | Trust/key/identity (eSec); Firmware/OTA (factory programming) | Not recorded |
| 12 | Health algorithms | [`firmware/shared/health-algorithms/`](../../firmware/shared/health-algorithms) | ECG, SpO2, blood pressure, glucose, sensor fusion and "advanced" estimators | Domain packages; Fusion/world model (eos control, eAI) | Not recorded |
| 13 | Factory test station | [`firmware/shared/factory-test/`](../../firmware/shared/factory-test) | Station test script with `--demo` mode; production flashing guide | Firmware/OTA/flashing; Simulation/HIL (HW30) | Not recorded |
| 14 | Shared constants guard | [`firmware/shared/tests/`](../../firmware/shared/tests) | Host test that compiles every hexadecimal macro in `firmware/shared` | Build/SDK/CI | Not recorded |
| 15 | Shared firmware placeholders | `firmware/shared/sensor-drivers/`, `firmware/shared/tflite-runtime/`, `firmware/shared/ebuild/` | `.gitkeep` only | Drivers (eos); Model management (eAI); Build (ebuild) | Not recorded |
| 16 | HEALTH-BAND Neuro firmware tree | [`firmware/health-band-neuro/`](../../firmware/health-band-neuro) | Zephyr sketch with sEMG, ECG/PPG, EDA and TENS threads; EDA, sEMG and TENS algorithms; duplicate EEG and GPS sources; 2 host tests | Domain packages; Protection/control (eos and independent hardware) | Not recorded |
| 17 | Device sketches | `firmware/health-key-ultra/src/main/main.c`, `firmware/health-ring/src/main/main.c`, `firmware/health-lab/src/main/main.c` | Zephyr entry points that wire the shared modules; include headers that are not in the repository | Domain packages | Not recorded |
| 18 | Legacy device placeholders | `firmware/smart-patch-pro/`, `firmware/smart-ring-pro/` | `.gitkeep` only | None | Not recorded |
| 19 | Firmware build and release tooling | [`firmware/build-system/`](../../firmware/build-system) | nRF5 SDK CMake target per device and tier; `eos_release.py` build, header, sign, package; 10 unit tests | Build/SDK/CI (ebuild, .github); release signing (ADR-205) | Not recorded |
| 20 | Web app | [`apps/web/`](../../apps/web) | React client, Express and tRPC server, Drizzle schema for MySQL, Manus OAuth, forge storage, WebSocket device simulator | Operator UX (gateway UI, eApps); Fleet/cloud (eFleet, deferred) | Not recorded |
| 21 | PWA prototypes | [`apps/web-app/`](../../apps/web-app) | Static single-page apps with service workers for two devices | Operator UX | Not recorded |
| 22 | Desktop prototypes | [`apps/desktop-app/`](../../apps/desktop-app) (`apps/desktop/` is a placeholder) | Python packages `healthband_desktop` and `healthkey_desktop` | Operator UX | Not recorded |
| 23 | Browser extension | [`apps/browser-extension/health-key-ultra/`](../../apps/browser-extension/health-key-ultra) | Manifest, background, content and popup scripts | Operator UX | Not recorded |
| 24 | Mobile hub specification | [`apps/mobile/`](../../apps/mobile) (`apps/mobile-app/` holds `.gitignore` files only) | Architecture, pairing-flow and UI specifications; no source | Operator UX | Not recorded |
| 25 | API definition and SDKs | [`api/`](../../api) | OpenAPI 3.1 definition (23 paths), static docs page, JavaScript, Python and Swift clients | No cluster; contract gap (EI29) | Not recorded |
| 26 | L1 verification | [`verification/`](../../verification) | Firmware syntax, static analysis, schematic and BOM checks, Python models of the algorithms, report writer | Simulation/HIL (EoSim); Build/SDK/CI | Not recorded |
| 27 | L2 simulations | [`simulation/`](../../simulation) | ECG front end, PPG and biosensor, power budget, signal integrity, five-scenario script | Simulation/HIL (EoSim) | Not recorded |
| 28 | Prototype and L3 tooling | [`prototype/`](../../prototype) | J-Link flashing, BLE commissioning, bring-up, calibration, environmental logging, sensor validation, L3 runner, checklists | Simulation/HIL; Firmware/OTA/flashing; Board (HW30) | Not recorded |
| 29 | Clinical | [`clinical/`](../../clinical) | Analysis pipeline with synthetic `--demo` data, plots, Clarke grid test; IRB protocol, consent form, regulatory strategies | Domain packages (independent evaluation gate) | Not recorded |
| 30 | Regulatory planning | [`regulatory/`](../../regulatory) | Planning documents for FDA, EU MDR, IEC 60601, IEC 62304, ISO 13485, ISO 14971, HIPAA, FCC, FTC, cybersecurity; hand-written CycloneDX SBOM | Domain packages (independent regulatory gate) | Not recorded |
| 31 | Patent material | [`patent/`](../../patent) | Provisional application, drawings and filing packages (duplicated under `devices/*/patent/`) | None | Not recorded |
| 32 | Academic material | [`academic/`](../../academic) | Four device papers and two white papers in Markdown and PDF | None | Not recorded |
| 33 | Personal portfolio material | [`eb1a/`](../../eb1a) | Personal evidence portfolio documents | None | Not recorded |
| 34 | Documentation | [`docs/`](../README.md) | Datasheets, wiki, publishing guide, compliance and reliability notes, Zephyr guides, images and media; this set | Documentation (EI17) | Not recorded |
| 35 | Branding placeholders | `branding/` | `.gitkeep` only in `design-system/`, `logos/`, `media/` | None | Not recorded |
| 36 | Legal | [`legal/LEGAL_AND_POLICY_PACKAGE.md`](../../legal/LEGAL_AND_POLICY_PACKAGE.md) | Legal and policy draft package | None | Not recorded |
| 37 | Roadmap | [`roadmap/README.md`](../../roadmap/README.md) | Phase plan for the four devices | None | Not recorded |
| 38 | CI and repository policy | [`.github/`](../../.github/PULL_REQUEST_TEMPLATE.md) | `firmware-test.yml`, `linked-issue.yml`, pull request template | Build/SDK/CI (.github) | Not recorded |
| 39 | Agent and process standards | [`.ai/`](../../.ai/architect.md), [`AGENTS.md`](../../AGENTS.md), [`CLAUDE.md`](../../CLAUDE.md), [`ORCHESTRATION.md`](../../ORCHESTRATION.md), [`MODES.md`](../../MODES.md), [`HANDOFF.md`](../../HANDOFF.md), [`MEMORY.md`](../../MEMORY.md), [`TASKS.md`](../../TASKS.md), [`QUALITY.md`](../../QUALITY.md), [`TESTING.md`](../../TESTING.md), [`VERIFY.md`](../../VERIFY.md), [`SECURITY-STANDARDS.md`](../../SECURITY-STANDARDS.md) | Role definitions, workflow, verification and secure-engineering rules | Build/SDK/CI (engineering agents, V1034) | Not recorded |
| 40 | Root reports and status documents | [`VERIFICATION_REPORT.md`](../../VERIFICATION_REPORT.md), [`L2_SIMULATION_REPORT.md`](../../L2_SIMULATION_REPORT.md), [`L3_VERIFICATION_REPORT.md`](../../L3_VERIFICATION_REPORT.md), [`SIMULATION_AND_COMPLIANCE_REPORT.md`](../../SIMULATION_AND_COMPLIANCE_REPORT.md), [`PRODUCT_MATURITY_ROADMAP.md`](../../PRODUCT_MATURITY_ROADMAP.md), [`TODO.md`](../../TODO.md) | Generated or hand-written status reports | Evidence (ADR-208, EI16) | Not recorded |

## Public interfaces

| Interface | Defined in | Consumers in the repository |
| --- | --- | --- |
| Shared firmware C APIs (`ble_*`, `ota_*`, `power_*`, `crash_*`, `data_buffer_*`, `provisioning_*`) | Headers in [`firmware/shared/`](../../firmware/shared) | Device sketches; ztest suites |
| Health algorithm C APIs (`ecg_*`, `spo2_*`, `bp_*`, `glucose_*`, `sensor_fusion_*`, `hba1c_*`, `vo2max_*`, `resp_rate_*`, `recovery_score_*`, `menstrual_cycle_*`, `eos_process_sample_pipeline`) | [`firmware/shared/health-algorithms/`](../../firmware/shared/health-algorithms) (only `ecg/ecg_algorithm.h` is present as a header) | Device sketches; Python models in [`verification/test_algorithms.py`](../../verification/test_algorithms.py) |
| BLE algorithm result packet `eos_algo_result_t` | [`firmware/shared/ble-stack/ble_manager.h`](../../firmware/shared/ble-stack/ble_manager.h) | Planned mobile hub ([`apps/mobile/HEALTH_HUB_ARCHITECTURE.md`](../../apps/mobile/HEALTH_HUB_ARCHITECTURE.md)) |
| HEALTH-BAND Neuro DSP API (`hbn_*`, `eeg_*`, `semg_*`, `ecg_*`, `tens_*`, `bac_*`, `gps_*`, `imu_*`, `ble_*`, `power_*`; result type `hbn_result_t`) | [`devices/health-band-neuro/firmware/include/health_band.h`](../../devices/health-band-neuro/firmware/include/health_band.h) (identical copy at [`firmware/health-band-neuro/health_band.h`](../../firmware/health-band-neuro/health_band.h)) | Unity host tests |
| TENS session API (`tens_controller_init`, `tens_run_session`, message queue `tens_msgq`) | [`firmware/health-band-neuro/algorithms/tens_controller.c`](../../firmware/health-band-neuro/algorithms/tens_controller.c) | `tens_thread_fn` in [`firmware/health-band-neuro/src/main/main.c`](../../firmware/health-band-neuro/src/main/main.c) |
| tRPC routers (`system`, `auth`, `devices`, `healthData`, `ecg`, `breathTest`, `tens`, `semg`, `vault`) | [`apps/web/server/routers.ts`](../../apps/web/server/routers.ts), [`apps/web/server/_core/systemRouter.ts`](../../apps/web/server/_core/systemRouter.ts) | Web client pages in [`apps/web/client/src/pages/`](../../apps/web/client/src/pages) |
| Simulator WebSocket `/api/ws/simulate` (server messages `connected`, `health`, `ecg`, `status`, `breathResult`; client messages `setDevice`, `triggerBreathTest`, `setTENS`) | [`apps/web/server/simulation.ts`](../../apps/web/server/simulation.ts) | [`apps/web/client/src/hooks/useSimulation.ts`](../../apps/web/client/src/hooks/useSimulation.ts) |
| REST API (OpenAPI 3.1, 23 paths, OAuth 2.0 and webhooks) | [`api/openapi/eos-health-api.yaml`](../../api/openapi/eos-health-api.yaml) | SDKs in [`api/sdks/`](../../api/sdks); no server in this repository implements these paths |
| Release script CLI (`--device`, `--tier`, `--version`, `--all`, `--sign-only`, `--bin`, `--no-build`) | [`firmware/build-system/eos_release.py`](../../firmware/build-system/eos_release.py) | Maintainers |
| Engineering CLIs (factory test, bring-up, calibration, environmental logger, BLE hardware test, L3 runner, sensor validation, clinical analysis, simulation scenarios) | Argument lists in the scripts named in [Subsystem detail](#subsystem-detail) | Maintainers; L3 runner calls L1 and L2 scripts |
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
    TENS["tens_controller (band only)"]
    MAIN --> BLE
    MAIN --> OTA
    MAIN --> PWR
    MAIN --> CRASH
    MAIN --> BUF
    MAIN --> PROV
    MAIN --> ALG
    MAIN --> TENS
    BLE -->|"offline: store"| BUF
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
    SIMS["simulation/"]
    L3["prototype/test-runner"]
    FACT["prototype/hardware-l3 and factory-test"]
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
  API["api/ OpenAPI and SDKs (no server)"]
  REL --> MAIN
  VER --> ALG
  L3 --> VER
  L3 --> SIMS
  FACT -. "J-Link and BLE (not run on hardware)" .-> MAIN
```

## Subsystem detail

One subsection per subsystem in the component table. "Tests" lists the test files that exist; "in CI" means [`.github/workflows/firmware-test.yml`](../../.github/workflows/firmware-test.yml) runs them at c258468.

### 1. HEALTH-BAND Neuro design folder

- **Path.** [`devices/health-band-neuro/`](../../devices/health-band-neuro).
- **Responsibility.** Product concept and hardware intent for the neural wristband (sEMG, ECG, PPG, EDA, TENS, GPS).
- **Public interface.** Documents only: [`HEALTH_BAND_Neuro_Standalone_Architecture.md`](../../devices/health-band-neuro/HEALTH_BAND_Neuro_Standalone_Architecture.md) (byte-identical copy in `hardware/`), [`hardware/ee/README.md`](../../devices/health-band-neuro/hardware/ee/README.md), [`hardware/cad/README.md`](../../devices/health-band-neuro/hardware/cad/README.md), [`hardware/pcb/rev-A-engineering/README.md`](../../devices/health-band-neuro/hardware/pcb/rev-A-engineering/README.md).
- **Internal structure.** `hardware/` (EE, CAD, PCB rev-A notes; `bom/`, `cad/`, `fabrication/`, `gerbers/`, `schematics/` hold `.gitkeep`), `firmware/` (subsystem 5), `patent/` (Markdown and PDF filing material, two zip packages), `academic/`, `eb1a/`, `roadmap/`, `docs/` (`.gitkeep`).
- **Dependencies.** None at build time.
- **Tests.** None.

### 2. HEALTH-KEY ULTRA design folder

- **Path.** [`devices/health-key-ultra/`](../../devices/health-key-ultra).
- **Responsibility.** USB-C key concept: [`README.md`](../../devices/health-key-ultra/README.md), firmware intent ([`firmware/README.md`](../../devices/health-key-ultra/firmware/README.md), which names "nRF5 SDK v17.1.0 or Zephyr RTOS v3.x"), CAD and EE notes ([`hardware/cad/ultra/README.md`](../../devices/health-key-ultra/hardware/cad/ultra/README.md), [`hardware/ee/README.md`](../../devices/health-key-ultra/hardware/ee/README.md)).
- **Internal structure.** `firmware/{ble-gatt,ebuild,flashing,nrf52840,src,tests,usb-hid}/` and the `hardware/` design folders hold `.gitkeep` only; `patent/` and `roadmap/FUTURE_PLANS.md` hold documents.
- **Dependencies and tests.** None.

### 3. HEALTH-RING design folder

- **Path.** [`devices/health-ring/`](../../devices/health-ring).
- **Responsibility.** Ring concept (base and Ultra tiers) and the only hardware source file for the ring: KiCad schematic [`hardware/pcb/health-ring.kicad_sch`](../../devices/health-ring/hardware/pcb/health-ring.kicad_sch).
- **Public interface.** [`firmware/ebuild.config`](../../devices/health-ring/firmware/ebuild.config): INI-style target, toolchain (`arm-none-eabi-gcc` 13.2), RTOS (`zephyr-3.6`) and feature keys; no tool reads it.
- **Internal structure.** `firmware/src/{ble,ml,power,sensors}/` and `firmware/boards/` hold `.gitkeep`.
- **Dependencies.** KiCad (no version recorded). **Tests.** [`verification/validate_hardware.py`](../../verification/validate_hardware.py) parses the schematic (manual run).

### 4. HEALTH-LAB design folder

- **Path.** [`devices/health-lab/`](../../devices/health-lab).
- **Responsibility.** Biosensor patch concept (base and Ultra) with KiCad schematic [`hardware/pcb/health-lab.kicad_sch`](../../devices/health-lab/hardware/pcb/health-lab.kicad_sch) and [`firmware/ebuild.config`](../../devices/health-lab/firmware/ebuild.config).
- **Internal structure.** `firmware/src/{biosensors,ble,power,sensors}/` and `firmware/boards/` hold `.gitkeep`.
- **Dependencies and tests.** As subsystem 3.

### 5. HEALTH-BAND Neuro DSP library

- **Path.** [`devices/health-band-neuro/firmware/`](../../devices/health-band-neuro/firmware).
- **Responsibility.** Host-portable signal processing for the wristband.
- **Public interface.** [`include/health_band.h`](../../devices/health-band-neuro/firmware/include/health_band.h): `hbn_init`, `hbn_start`, `hbn_stop`, `hbn_process`; `eeg_compute_band_power`, `eeg_classify_state`; `semg_classify_gesture`; `ecg_compute_hrv`, `ecg_detect_r_peak`; `gps_parse_nmea`, `gps_get_fix`; `imu_detect_fall`; driver-level declarations (`tens_*`, `bac_*`, `ble_*`, `power_*`) whose sources are absent.
- **Internal structure.** `src/eeg/eeg_filter.c`, `src/ecg/ecg_hrv.c`, `src/semg/semg_gesture.c`, `src/gps/gps_nmea.c`; `tests/` with vendored Unity 2.6.3; [`CMakeLists.txt`](../../devices/health-band-neuro/firmware/CMakeLists.txt) adds the test tree and guards the nRF52840 ELF behind `EOS_BUILD_FIRMWARE_ELF`, which fails at configure time with the missing files named.
- **Dependencies.** C compiler, CMake 3.20, libm, Unity (vendored).
- **Tests.** `tests/test_eeg_filter.c`, `test_ecg_hrv.c`, `test_semg_gesture.c`, `test_gps_nmea.c`: 4 ctest targets, in CI (matrix entry "health-band-neuro (devices tree)", expected count 4). A comment in [`firmware/health-band-neuro/tests/CMakeLists.txt`](../../firmware/health-band-neuro/tests/CMakeLists.txt) names this tree as the maintained copy.

### 6. BLE manager

- **Path.** [`firmware/shared/ble-stack/`](../../firmware/shared/ble-stack) (`ble_manager.c`, 331 lines).
- **Responsibility.** Zephyr Bluetooth LE peripheral role.
- **Public interface.** `ble_manager_init(ble_event_cb_t)`, `ble_start_advertising(BLE_ADV_FAST | BLE_ADV_SLOW)`, `ble_set_conn_interval`, `ble_enter_advertising_only`, `ble_disable`, `ble_start_safe_boot_advertising`, `ble_notify_ecg`, `ble_notify_ppg`, `ble_notify_algo_result`, `ble_notify_ota_status`, `ble_notify_ota_progress`, `ble_notify_ota_retransmit`, `ble_get_state`, `ble_is_connected`; states `ble_state_t` (`OFF`, `ADVERTISING`, `CONNECTING`, `CONNECTED`, `BONDING`, `SAFE_BOOT`); events `ble_event_t`.
- **Internal structure.** Connection callbacks (`connected`, `disconnected`, `security_changed`, `le_param_updated`) negotiate MTU, PHY and data length; a delayable work item reconnects; when no peer is connected the notify functions write to the data buffer instead (`SENSOR_TYPE_ECG` with `DATA_FLAG_CRITICAL`, `SENSOR_TYPE_SUMMARY` with `DATA_FLAG_ALERT`). GATT attributes are declared `extern` "defined in ble_gatt.c", which is not in the repository.
- **Dependencies.** Zephyr `bluetooth`, `settings`; data buffer.
- **Tests.** None.

### 7. OTA manager

- **Path.** [`firmware/shared/ota/`](../../firmware/shared/ota) (`ota_manager.c`, 247 lines).
- **Responsibility.** Receive an image over BLE into the secondary slot and hand it to MCUboot.
- **Public interface.** `ota_init(image_size, sha256, signature)`, `ota_write_chunk(offset, data, len)`, `ota_confirm_image`, `ota_get_state`, `eos_verify_ed25519`; states `ota_state_t` (`IDLE`, `INIT`, `RECEIVING`, `VERIFYING`, `APPLYING`, `COMPLETE`, `ERROR`, `ROLLBACK`); BLE status and error codes in [ERROR-HANDLING.md](ERROR-HANDLING.md#error-model-and-codes).
- **Internal structure.** Opens `slot1_partition` with `flash_area_open`; `ota_verify_and_apply` checks digest and signature, then calls Zephyr's MCUboot API `boot_request_upgrade(BOOT_UPGRADE_TEST)` and reboots; `ota_confirm_image` calls `boot_write_img_confirmed` on the next start. The signature helper is in [`firmware/shared/provisioning/crypto.c`](../../firmware/shared/provisioning/crypto.c).
- **Dependencies.** Zephyr `dfu/mcuboot`, flash map; provisioning (verification key).
- **Tests.** None. Design home is eFirmware and eBoot (EC09, EC16); see [Gaps](#gaps).

### 8. Power manager

- **Path.** [`firmware/shared/power/`](../../firmware/shared/power) (`power_manager.c`, 254 lines).
- **Responsibility.** Battery, charging and power-state policy.
- **Public interface.** `power_manager_init(power_event_cb_t)`, `power_update_battery`, `power_set_state`, `power_activity_event`, `power_get_battery_percent`, `power_get_battery_mv`, `power_is_charging`, `power_get_state`; states `ACTIVE`, `IDLE`, `SLEEP`, `DEEP_SLEEP`, `CHARGING`; events `BATTERY_LOW` (below 20 %), `BATTERY_CRITICAL` (below 5 %), `CHARGING_START`, `CHARGING_COMPLETE`, `THERMAL_THROTTLE`; `sensor_rate_t` `OFF`, `LOW`, `FULL`.
- **Internal structure.** PMIC register access over `i2c1` (`pmic_read`, `pmic_write`), a power thread, and device-level PM through `pm_device_action_run`. Board hooks `nrf_adc_read_vbatt`, `sensor_set_rate` and `rtc_set_wakeup` are declared but not defined in the repository.
- **Dependencies.** Zephyr I2C and PM. **Tests.** None.

### 9. Crash recovery

- **Path.** [`firmware/shared/crash-recovery/`](../../firmware/shared/crash-recovery) (`crash_recovery.c`, 261 lines).
- **Responsibility.** Fault capture and progress supervision.
- **Public interface.** `crash_recovery_init`, `crash_record`, `crash_register_thread(thread, name, timeout_ms)`, `crash_thread_kick`, `crash_enter_safe_boot`, `crash_clear_log`, `crash_get_log`; `crash_type_t` (watchdog, hard, bus, usage, memory fault, stuck thread, stack overflow, assert); `EOS_FW_VERSION` `0x01000000`.
- **Internal structure.** Hardware watchdog `wdt0` with `WDT_FLAG_RESET_SOC`; a watchdog thread checks registered thread kicks; `k_sys_fatal_error_handler` records PC, LR and SP; an 8-entry log in `crash_log_partition`; after three consecutive crash boots the module enters safe boot and starts safe-boot advertising.
- **Dependencies.** Zephyr watchdog, flash map; BLE manager. **Tests.** None.

### 10. Data buffer

- **Path.** [`firmware/shared/data-buffer/`](../../firmware/shared/data-buffer) (`data_buffer.c`, 290 lines).
- **Responsibility.** Persist sensor records while no peer is connected and replay them on sync.
- **Public interface.** `data_buffer_init`, `data_buffer_write(type, flags, payload, len)`, `data_buffer_sync_start(cb)`, `data_buffer_clear`, `data_buffer_get_record_count`, `data_buffer_get_bytes_used`, `data_buffer_is_overflow`; `sensor_type_t` codes `0x01` to `0x10`; flags `DATA_FLAG_CRITICAL`, `DATA_FLAG_ALERT`, `DATA_FLAG_COMPRESSED`.
- **Internal structure.** Ring of records in `data_buffer_partition` (44 KB per [`tests/app.overlay`](../../firmware/shared/data-buffer/tests/app.overlay)) with a packed header; non-critical records are dropped first when full; the sync callback may return `-EAGAIN` to pause.
- **Dependencies.** Zephyr flash map.
- **Tests.** Zephyr ztest suite [`tests/src/test_data_buffer.c`](../../firmware/shared/data-buffer/tests/src/test_data_buffer.c) (7 `ZTEST` cases, `native_sim` with a flash simulator); not in CI.

### 11. Provisioning

- **Path.** [`firmware/shared/provisioning/`](../../firmware/shared/provisioning).
- **Responsibility.** Factory identity and calibration record.
- **Public interface.** `provisioning_load`, `provisioning_write`, `provisioning_apply`, `provisioning_is_done`, `provisioning_get_device_type`, `provisioning_get_serial`, `provisioning_get_calibration`, `provisioning_gatt_write`; `device_type_t` (`HEALTH_KEY_ULTRA` `0x01` to `HEALTH_LAB` `0x04`); packed `prov_calibration_t` and `prov_data_t`.
- **Internal structure.** Record in `provisioning_partition`; device sketches select the Ultra tier from calibration fields; `crypto.c` implements `eos_verify_ed25519` for the OTA manager.
- **Dependencies.** Zephyr flash map and Bluetooth GATT.
- **Tests.** Zephyr ztest suite [`tests/src/test_crypto.c`](../../firmware/shared/provisioning/tests/src/test_crypto.c) (3 cases); not in CI.

### 12. Health algorithms

- **Path.** [`firmware/shared/health-algorithms/`](../../firmware/shared/health-algorithms).
- **Responsibility.** On-device estimators for all four devices.
- **Public interface.** `ecg_algorithm_init`, `ecg_process_sample`, `ecg_get_result`, `ecg_reset` ([`ecg/ecg_algorithm.h`](../../firmware/shared/health-algorithms/ecg/ecg_algorithm.h)); `spo2_process_sample`; `bp_algorithm_init`, `bp_on_r_peak`, `bp_on_ppg_sample`; `glucose_algorithm_init`, `glucose_process_reading` (Kalman filter, drift and temperature compensation); `sensor_fusion_init`, `sensor_fusion_update` (24-feature vector, rule-based health, stress and sleep, alert generation); `hba1c_estimate`, `vo2max_estimate`, `temperature_skin_to_core`, `resp_rate_process`, `recovery_score_compute`, `menstrual_cycle_update`, `eos_process_sample_pipeline` ([`advanced/advanced_algorithms.c`](../../firmware/shared/health-algorithms/advanced/advanced_algorithms.c)).
- **Internal structure.** Six source files; headers other than ECG are absent. `sensor_fusion.c` declares `extern int tflite_run_inference(...)` for a TensorFlow Lite Micro model; [`firmware/shared/tflite-runtime/`](../../firmware/shared/tflite-runtime) holds only `.gitkeep`. Calibration steps are in [`CALIBRATION_PROCEDURES.md`](../../firmware/shared/health-algorithms/CALIBRATION_PROCEDURES.md).
- **Dependencies.** Zephyr kernel, libm.
- **Tests.** No C tests. Python re-implementations are tested in [`verification/test_algorithms.py`](../../verification/test_algorithms.py), [`verification/test_glucose_warmup.py`](../../verification/test_glucose_warmup.py) and [`verification/test_vo2max_model.py`](../../verification/test_vo2max_model.py); not in CI at c258468.

### 13. Factory test station

- **Path.** [`firmware/shared/factory-test/`](../../firmware/shared/factory-test).
- **Responsibility.** Per-unit station test and production flashing procedure.
- **Public interface.** [`eos_factory_test.py`](../../firmware/shared/factory-test/eos_factory_test.py) with `--device`, `--serial`, `--station`, `--demo`; classes `TestResult`, `FactoryTestReport`, `EosFactoryTest`; JSON report writer. Procedure: [`PRODUCTION_FLASHING_GUIDE.md`](../../firmware/shared/factory-test/PRODUCTION_FLASHING_GUIDE.md).
- **Internal structure.** One committed demo report in `factory_reports/`.
- **Dependencies.** Python 3. **Tests.** None.

### 14. Shared constants guard

- **Path.** [`firmware/shared/tests/CMakeLists.txt`](../../firmware/shared/tests/CMakeLists.txt).
- **Responsibility.** Fail the build if any hexadecimal macro in `firmware/shared` is not a valid integer constant.
- **Internal structure.** At configure time CMake scans the headers and sources, generates one C file that uses every macro, and stops with `FATAL_ERROR` if none are found.
- **Tests.** 1 ctest target (`test_shared_constants`), in CI (expected count 1).

### 15. Shared firmware placeholders

`firmware/shared/sensor-drivers/`, `firmware/shared/tflite-runtime/` and `firmware/shared/ebuild/` contain only `.gitkeep`, while [`firmware/shared/README.md`](../../firmware/shared/README.md) lists Sensor Drivers and TFLite Runtime as modules and eBuild as the build system. The design homes are eos drivers, eAI model admission (EC11) and ebuild (EC01, EC05).

### 16. HEALTH-BAND Neuro firmware tree

- **Path.** [`firmware/health-band-neuro/`](../../firmware/health-band-neuro).
- **Responsibility.** Zephyr application for the wristband and the only physical-output code in the repository (TENS).
- **Public interface.** `tens_controller_init`, `tens_run_session(const tens_command_t *)`, `tens_msgq`; EDA and sEMG algorithms in `algorithms/eda_algorithm.c` and `algorithms/semg_algorithm.c`; `health_band.h` (identical to subsystem 5's header).
- **Internal structure.** `src/main/main.c` defines threads `semg`, `ecg_ppg`, `eda`, `tens` and `algorithm`, registers four of them with crash recovery (timeouts 1000, 2000, 500 and 60000 ms), and includes `band_sensors.h`, `band_ble_services.h`, `semg_algorithm.h`, `eda_algorithm.h` and `tens_controller.h`, which are not in the repository. `src/eeg/eeg_filter.c` and `src/gps/gps_nmea.c` are byte-identical to subsystem 5.
- **TENS control path.** The `tens` thread waits on `tens_msgq` ("TENS command from BLE"), rejects commands above 80 mA or 1800 s, then calls `tens_run_session`, which checks electrode impedance (500 to 5000 ohm) through `band_sensors_measure_electrode_impedance`, limits charge per phase to 50 microcoulombs by shortening the pulse, ramps intensity up and down in 20 steps, polls the queue for `TENS_MODE_STOP`, and finally disables the H-bridge and sets the current to zero. `tens_controller.c` is the only caller of the `band_sensors_tens_*` output functions.
- **Dependencies.** Zephyr kernel and PWM; shared modules; absent board sensor layer.
- **Tests.** `tests/test_eeg_filter.c` and `tests/test_gps_nmea.c` (2 ctest targets, in CI, expected count 2); `test_ecg_hrv.c` and `test_semg_gesture.c` are skipped at configure time because their modules are absent here.

```mermaid
flowchart LR
  BLEIN["BLE service (band_ble_services.h, absent)"] -->|"tens_command_t"| Q["tens_msgq (depth 4)"]
  Q --> TT["tens_thread_fn: reject over 80 mA or 1800 s"]
  TT --> RUN["tens_run_session"]
  RUN --> IMP{"Electrode impedance 500 to 5000 ohm?"}
  IMP -->|"no"| ABORT["Abort, log error"]
  IMP -->|"yes"| RAMP["Charge limit, ramp up 20 steps"]
  RAMP --> LOOP["Biphasic pulses until duration or TENS_MODE_STOP"]
  LOOP --> DOWN["Ramp down, H-bridge off, current 0"]
  RUN --> OUT["band_sensors_tens_* (absent board layer)"]
```

### 17. Device sketches

- **Paths.** `firmware/health-key-ultra/src/main/main.c` (167 lines; USB device status callback, `sensor` and `algorithm` threads), `firmware/health-ring/src/main/main.c` (238 lines; `sensor` and `algorithm` threads; Ultra tier when `ecg_gain > 1000`), `firmware/health-lab/src/main/main.c` (177 lines; `biosensor` thread with a 10-minute watchdog timeout, `ppg` thread, `patch_lifetime_check`).
- **Responsibility.** Start order: provisioning load and apply, power, data buffer, BLE, `ota_confirm_image`, thread registration (sequence in [EXECUTION-FLOW.md](EXECUTION-FLOW.md#device-firmware-start-as-written-not-run-on-a-device)).
- **Dependencies.** Shared modules; absent per-device headers (`../sensors/*_sensors.h`, `../ble/*_ble_services.h`).
- **Tests.** None; [`verification/check_firmware_syntax.py`](../../verification/check_firmware_syntax.py) checks syntax and structure (manual).

### 18. Legacy device placeholders

`firmware/smart-patch-pro/` and `firmware/smart-ring-pro/` hold only `.gitkeep`. [`docs/README.md`](../README.md) still links `devices/smart-ring-pro/` and `devices/smart-patch-pro/`, which do not exist (tracked in [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117)).

### 19. Firmware build and release tooling

- **Path.** [`firmware/build-system/`](../../firmware/build-system).
- **Responsibility.** Cross-build and package device firmware.
- **Public interface.** [`CMakeLists.txt`](../../firmware/build-system/CMakeLists.txt): cache variables `EOS_DEVICE`, `EOS_RING_TIER`, `EOS_LAB_TIER`, `NRF5_SDK_PATH`; per-device `NRF_DEVICE`, `SOFTDEVICE` `s140` `7.3.0`, `EOS_SENSORS`, `EOS_FEATURES`; version `EOS_FW_VERSION` 1.0.0. [`eos_release.py`](../../firmware/build-system/eos_release.py): `build_firmware`, `add_mcuboot_header` (32-byte header, slot-size check), `sign_firmware` (Ed25519), `create_ota_package` (SUIT-style JSON manifest and zip), `write_release_notes`; `DEVICES` table with MCU, SoftDevice, tiers, flash and slot sizes.
- **Internal structure.** Release output goes to `firmware/releases/<version>/<device>/`.
- **Dependencies.** arm-none-eabi GCC, nRF5 SDK 17.1.0 (path only), Python `cryptography`.
- **Tests.** [`test_eos_release.py`](../../firmware/build-system/test_eos_release.py): 10 unittest cases (header layout, slot size, header skip, release notes); not in CI at c258468.

### 20. Web app

- **Path.** [`apps/web/`](../../apps/web) (built from a Manus web-app template, [`apps/web/README.md`](../../apps/web/README.md)).
- **Responsibility.** Browser dashboard for device data, ECG, breath test, TENS and sEMG history and a file vault; all live data comes from the simulator.
- **Public interface.** tRPC at `/api/trpc` (routers in [`server/routers.ts`](../../apps/web/server/routers.ts): `devices.list/pair/update/delete/getLatestFirmware`, `healthData.addReading/getReadings/getLiveData`, `ecg.saveSession/getSessions/getMockWaveform`, `breathTest.submit/getHistory`, `tens.saveSession/getHistory`, `semg.addGesture/getGestures/updateGesture/deleteGesture`, `vault.getFiles/addFile/deleteFile`, `auth.me/logout`, `system.health/notifyOwner`); OAuth callback ([`server/_core/oauth.ts`](../../apps/web/server/_core/oauth.ts)); storage proxy ([`server/_core/storageProxy.ts`](../../apps/web/server/_core/storageProxy.ts)); simulator WebSocket ([`server/simulation.ts`](../../apps/web/server/simulation.ts)).
- **Internal structure.** `server/_core/index.ts` starts Express, registers storage proxy, OAuth and the simulator, mounts tRPC, and serves Vite (development) or static files. `server/db.ts` holds Drizzle queries; `drizzle/schema.ts` defines nine tables with three migrations. `client/src/` has 13 pages, a `useSimulation` hook and 53 template UI components under `components/ui/`. Template helpers `llm.ts`, `imageGeneration.ts`, `voiceTranscription.ts`, `map.ts`, `dataApi.ts` and `heartbeat.ts` exist in `server/_core/` and are not called by the app routers. `apps/web/healthkey/vitals.py` is a separate Python module (SpO2, blood pressure, temperature, respiratory rate) with its own test.
- **Dependencies.** Node.js, pnpm 10.4.1, React 19, tRPC 11, Express 4, Drizzle with `mysql2`, `ws`, `zod`; MySQL; Manus OAuth and forge APIs (see [DEPENDENCY-GRAPH.md](DEPENDENCY-GRAPH.md)).
- **Tests.** Vitest specs [`server/auth.logout.test.ts`](../../apps/web/server/auth.logout.test.ts) (1) and [`server/eos.health.test.ts`](../../apps/web/server/eos.health.test.ts) (5); [`healthkey/test_vitals.py`](../../apps/web/healthkey/test_vitals.py) (10); none in CI at c258468.

```mermaid
flowchart LR
  subgraph Client["client/src"]
    PAGES["13 pages"]
    HOOK["useSimulation"]
    TRPCC["lib/trpc.ts"]
  end
  subgraph Server["server"]
    IDX["_core/index.ts (Express)"]
    OAUTH["_core/oauth.ts"]
    CTX["_core/context.ts and trpc.ts"]
    RT["routers.ts"]
    DBTS["db.ts"]
    STO["storage.ts and storageProxy.ts"]
    SIM["simulation.ts"]
  end
  MYSQL[("MySQL: 9 tables")]
  FORGE["Manus OAuth and forge storage"]
  PAGES --> TRPCC --> IDX --> CTX --> RT --> DBTS --> MYSQL
  HOOK <-->|"/api/ws/simulate"| SIM
  IDX --> OAUTH --> FORGE
  RT --> STO --> FORGE
```

### 21. PWA prototypes

- **Path.** [`apps/web-app/`](../../apps/web-app): `health-band-neuro/` and `health-key-ultra/`, each `index.html`, `manifest.json` and service worker `sw.js`.
- **Responsibility.** Static demonstration dashboards. No build step, no device link code (no Web Bluetooth, WebUSB or WebHID calls in `apps/`).
- **Tests.** None.

### 22. Desktop prototypes

- **Path.** [`apps/desktop-app/`](../../apps/desktop-app).
- **Public interface.** `healthband_desktop` ([`ecg.py`](../../apps/desktop-app/health-band-neuro/src/healthband_desktop/ecg.py) `ECGProcessor`, `eeg.py` `EEGProcessor`, `gps.py` `GPSTracker`, `vitals.py` `VitalsMonitor`); `healthkey_desktop` (`biometric.py` `BiometricAuth`, `crypto.py` `CryptoEngine`, `health_monitor.py` `HealthMonitor`, `session.py` `SessionManager`).
- **Internal structure.** `setup.py` per package; committed `*.egg-info/` directories; `apps/desktop/` is a placeholder.
- **Dependencies.** numpy and scipy without versions ([`apps/desktop-app/health-band-neuro/setup.py`](../../apps/desktop-app/health-band-neuro/setup.py)).
- **Tests.** `health-band-neuro/tests/test_ecg.py` (6), `test_eeg.py` (4), `health-key-ultra/tests/test_crypto.py` (6); not in CI at c258468.

### 23. Browser extension

- **Path.** [`apps/browser-extension/health-key-ultra/`](../../apps/browser-extension/health-key-ultra): [`manifest.json`](../../apps/browser-extension/health-key-ultra/manifest.json), `background.js`, `content.js`, `popup/`.
- **Responsibility.** Prototype companion for the USB key; no build step. **Tests.** None.

### 24. Mobile hub specification

- **Path.** [`apps/mobile/`](../../apps/mobile).
- **Responsibility.** The planned single phone app for all devices: [`README.md`](../../apps/mobile/README.md) (React Native with Expo SDK 51+, `react-native-ble-plx`, GATT profile), [`HEALTH_HUB_ARCHITECTURE.md`](../../apps/mobile/HEALTH_HUB_ARCHITECTURE.md) (React Native 0.74), [`PAIRING_FLOW_SPECIFICATION.md`](../../apps/mobile/PAIRING_FLOW_SPECIFICATION.md) (screens S1 onward, firmware version check), [`docs/app_architecture.md`](../../apps/mobile/docs/app_architecture.md) and [`docs/mobile_app_ui.md`](../../apps/mobile/docs/mobile_app_ui.md) (product name "eHealth365", React Native 0.73+).
- **Internal structure.** `src/`, `android/`, `ios/` hold `.gitkeep`; `apps/mobile-app/*/` hold `.gitignore` only.
- **Tests.** None.

### 25. API definition and SDKs

- **Path.** [`api/`](../../api).
- **Public interface.** [`openapi/eos-health-api.yaml`](../../api/openapi/eos-health-api.yaml), version 1.0.0: `/oauth/authorize`, `/oauth/token`, `/user`, `/devices`, `/devices/{device_id}`, `/devices/{device_id}/battery`, `/heart-rate`, `/heart-rate/summary`, `/hrv`, `/spo2`, `/ecg`, `/ecg/{recording_id}/waveform`, `/blood-pressure`, `/hba1c`, `/glucose`, `/biomarkers`, `/sleep`, `/activity`, `/activity/workouts`, `/recovery`, `/stress`, `/webhooks`, `/webhooks/{webhook_id}`; production and sandbox servers. SDKs: JavaScript `@eos-health/api` 1.0.0 (`EosHealthClient` with one resource class per path group, [`src/errors.ts`](../../api/sdks/javascript/src/errors.ts)); Python `eos_health` 1.0.0 ([`client.py`](../../api/sdks/python/eos_health/client.py), [`exceptions.py`](../../api/sdks/python/eos_health/exceptions.py)); Swift `EosHealthClient` ([`EosHealthClient.swift`](../../api/sdks/swift/Sources/EosHealth/EosHealthClient.swift), no `Package.swift`). Static page [`docs/index.html`](../../api/docs/index.html).
- **Dependencies.** Python `requests>=2.28.0`; JavaScript dev tools only.
- **Tests.** [`api/sdks/python/tests/`](../../api/sdks/python/tests): 11 cases in three files; not in CI at c258468.

### 26. L1 verification

- **Path.** [`verification/`](../../verification).
- **Public interface.** [`run_all_checks.py`](../../verification/run_all_checks.py) runs `check_firmware_syntax.py`, `test_algorithms.py`, `test_vo2max_model.py`, `static_analysis.py` and `validate_hardware.py` and rewrites [`VERIFICATION_REPORT.md`](../../VERIFICATION_REPORT.md); [`run_l2_verification.py`](../../verification/run_l2_verification.py) runs the simulations; [`test_corner_cases.py`](../../verification/test_corner_cases.py) writes [`corner_case_report.json`](../../verification/corner_case_report.json).
- **Internal structure.** Checkers (`check_firmware_syntax.py`: comment stripping, continuation joining, schematic check; `static_analysis.py`: `analyze_file`, `run_analysis`; `validate_hardware.py`: `validate_kicad_schematic`, `validate_bom`, `validate_power_budget`) and Python models of the C algorithms.
- **Dependencies.** Python 3, numpy (unpinned).
- **Tests.** 10 `test_*.py` files with 46 `test_*` functions and 146 inline `test(...)` checks (`test_corner_cases.py` makes 92 inline checks and has no `test_*` function; `test_algorithms.py` has 10 functions and 51 inline checks); not in CI at c258468.

### 27. L2 simulations

- **Path.** [`simulation/`](../../simulation).
- **Public interface.** `run_ecg_simulation` ([`ecg/ecg_frontend_sim.py`](../../simulation/ecg/ecg_frontend_sim.py)), `run_ppg_biosensor_simulation` ([`ppg-spo2/ppg_biosensor_sim.py`](../../simulation/ppg-spo2/ppg_biosensor_sim.py)), `run_power_simulation` ([`power/power_budget_sim.py`](../../simulation/power/power_budget_sim.py)), `run_signal_integrity_simulation` ([`signal-integrity/signal_integrity_sim.py`](../../simulation/signal-integrity/signal_integrity_sim.py)); [`ebuild/eos_ebuild_full_sim.py`](../../simulation/ebuild/eos_ebuild_full_sim.py) with `--scenario` (`ble_pairing`, `clinical_alert`, `ota_update`, `power_budget`, `algorithm_regression`) and `--ci`.
- **Internal structure.** Results under `simulation/ebuild/results/*.json` and `simulation/plots/`; summary in [`L2_SIMULATION_REPORT.md`](../../L2_SIMULATION_REPORT.md).
- **Dependencies.** numpy, scipy, matplotlib (unpinned). Not an ebuild run despite the folder name.
- **Tests.** [`verification/test_run_l2_verification.py`](../../verification/test_run_l2_verification.py) (1).

### 28. Prototype and L3 tooling

- **Path.** [`prototype/`](../../prototype).
- **Public interface.**
  - [`bring-up/jlink/flash_all_devices.sh`](../../prototype/bring-up/jlink/flash_all_devices.sh) (J-Link and nRF command-line tools) with [`test_flash_all_devices.py`](../../prototype/bring-up/jlink/test_flash_all_devices.py) (2).
  - [`hardware-l3/bringup/eos_bringup.py`](../../prototype/hardware-l3/bringup/eos_bringup.py) (`--device`, `--unit`, `--batch`, `--jlink-sn`, `--ppkii`, `--duration`): steps `step_visual_inspection`, `step_power_on_check`, `step_jlink_connect`, `step_flash_firmware`, `step_post_flash_test`, `step_provisioning`, `step_factory_sensor_test`, `step_final_qc`; PPK II profile to CSV; tests (10).
  - [`hardware-l3/calibration/factory_calibration.py`](../../prototype/hardware-l3/calibration/factory_calibration.py) (`--device`, `--addr`, `--serial`, `--unit`, `--full`, `--report`, `--verify`, `--label`): `CalibrationDB` (SQLite at `prototype/hardware-l3/database/calibration.db`, created at run time), `BLECalibrator` over a calibration GATT characteristic, QR label; tests (10).
  - [`hardware-l3/environmental/env_test_logger.py`](../../prototype/hardware-l3/environmental/env_test_logger.py) (`--test`, `--device`, `--addr`, `--serial`, `--cycles`, `--report`); tests (6).
  - [`hardware-l3/ble_hardware_test.py`](../../prototype/hardware-l3/ble_hardware_test.py) (`--scan`, `--addr`, `--device`, `--stability`, `--hours`, `--vna`, `--ota`, `--all`); tests (3).
  - [`ble-commissioning/ble_commissioning.py`](../../prototype/ble-commissioning/ble_commissioning.py) (VNA antenna tuning guide).
  - [`sensor-validation/sensor_validation_suite.py`](../../prototype/sensor-validation/sensor_validation_suite.py) (`--sim`, `--device`, `--test`): ECG, SpO2, HbA1c protocol, glucose, sEMG and TENS-safety checks on generated signals.
  - [`test-runner/run_l3_verification.py`](../../prototype/test-runner/run_l3_verification.py) (`--sim` default, `--device`, `--suite`, `--report`): `SUITES` table calling L1 and L2 scripts with 60 or 120 second timeouts, simulated BLE and reliability checks, report writer; tests (8).
- **Internal structure.** Checklists and procedures: [`HARDWARE_BRINGUP_CHECKLIST.md`](../../prototype/bring-up/HARDWARE_BRINGUP_CHECKLIST.md), [`PCB_ORDERING_SPECS.md`](../../prototype/bring-up/pcb-ordering/PCB_ORDERING_SPECS.md), [`PRODUCTION_FLASHING_WALKTHROUGH.md`](../../prototype/hardware-l3/PRODUCTION_FLASHING_WALKTHROUGH.md), [`RELIABILITY_TEST_PROCEDURES.md`](../../prototype/reliability/RELIABILITY_TEST_PROCEDURES.md). Committed reports in `test-runner/reports/`.
- **Dependencies.** bleak, pylink-square, pyserial (imported lazily, unpinned); SEGGER J-Link; Nordic PPK II.

```mermaid
flowchart LR
  L3["run_l3_verification.py (--sim)"] --> L1["verification/ scripts"]
  L3 --> L2["simulation/ scripts"]
  L3 --> SV["sensor_validation_suite.py --sim"]
  BU["eos_bringup.py"] -->|"pylink SWD"| JL["J-Link probe"]
  FL["flash_all_devices.sh"] --> JL
  CAL["factory_calibration.py"] -->|"bleak GATT"| DUT["Device under test (none built)"]
  ENV["env_test_logger.py"] --> DUT
  BHT["ble_hardware_test.py"] --> DUT
  JL --> DUT
  CAL --> SQL[("calibration.db (run time)")]
  L3 --> RPT["L3 report (Markdown)"]
```

### 29. Clinical

- **Path.** [`clinical/`](../../clinical).
- **Public interface.** [`analysis/clinical_analysis_pipeline.py`](../../clinical/analysis/clinical_analysis_pipeline.py) (`--demo`, `--all`, `--device`, `--analysis`, `--data`): `bland_altman_analysis`, `clarke_error_grid`, `roc_analysis`, `spo2_arms_analysis`, `generate_demo_data`, `run_full_analysis`; [`analysis/visualize_clinical_results.py`](../../clinical/analysis/visualize_clinical_results.py). Planning documents: [`IRB_PROTOCOL.md`](../../clinical/IRB_PROTOCOL.md), [`INFORMED_CONSENT_FORM.md`](../../clinical/INFORMED_CONSENT_FORM.md), `regulatory/` strategies (FDA, CE MDR, HIPAA).
- **Internal structure.** Demo results in `analysis/results/` (JSON and one PNG).
- **Dependencies.** numpy, scipy, matplotlib, scikit-learn (unpinned).
- **Tests.** [`analysis/test_clarke_zone_d.py`](../../clinical/analysis/test_clarke_zone_d.py) (6); not in CI at c258468.

### 30. Regulatory planning

- **Path.** [`regulatory/`](../../regulatory): `baa/`, `biocompatibility/`, `capa/`, `clinical-protocols/`, `clinical-validation/`, `cybersecurity/`, `eu-mdr/`, `fcc/`, `fda/` (four submissions drafts), `ftc/`, `hipaa/`, `iec60601/`, `iso13485/`, `labeling/`, `master/`, `pms/`, `risk-management/`, `sbom/`, `software-lifecycle/`.
- **Responsibility.** Planning material for the independent regulatory gate that the catalog requires of a domain package. Several documents carry completion status (for example [`IEC62304_SOFTWARE_LIFECYCLE.md`](../../regulatory/software-lifecycle/IEC62304_SOFTWARE_LIFECYCLE.md) "Complete — Ready for FDA Submission"); these are claims under EI16.
- **Internal structure.** [`sbom/CYCLONEDX_SBOM.json`](../../regulatory/sbom/CYCLONEDX_SBOM.json) is a hand-written CycloneDX 1.5 document with 12 components (see [DEPENDENCY-GRAPH.md](DEPENDENCY-GRAPH.md#licence-notes)).
- **Tests.** None.

### 31. to 33. Patent, academic and personal portfolio material

[`patent/`](../../patent) (filing packages for HEALTH-BAND Neuro and HEALTH-KEY ULTRA, duplicated under `devices/*/patent/`), [`academic/`](../../academic) (four IEEE-style papers and two white papers, each as Markdown and PDF; `citations/`, `conference-paper/`, `journal/`, `preprint/`, `thesis/`, `white-paper/` hold `.gitkeep`) and [`eb1a/`](../../eb1a) (personal evidence portfolio). They have no code, no build role and no home in the organisation design; academic results tables are claims tracked by EI16 and open issues [#126](https://github.com/embeddedos-org/eos-health/issues/126) to [#129](https://github.com/embeddedos-org/eos-health/issues/129).

### 34. Documentation

- **Path.** [`docs/`](../README.md).
- **Content.** [`datasheets/`](../datasheets/HEALTH-RING_Datasheet_v1.0.md) (four devices, Markdown and PDF), [`wiki/`](../wiki/Home.md) (six pages), [`publishing/health-key-ultra/`](../publishing/health-key-ultra/PUBLISHING_GUIDE.md), [`HIPAA_AND_FDA_COMPLIANCE.md`](../HIPAA_AND_FDA_COMPLIANCE.md), [`RELIABILITY_SPECIFICATIONS.md`](../RELIABILITY_SPECIFICATIONS.md), [`CONTRIBUTING-zephyr.md`](../CONTRIBUTING-zephyr.md), [`zephyr-lts-watch.md`](../zephyr-lts-watch.md), `images/`, `screenshots/` and `media/` (most of the committed media), and this set in `architecture/`. `api/`, `developer-guide/` and `user-guide/` hold `.gitkeep`.

### 35. to 37. Branding, legal and roadmap

`branding/` holds three `.gitkeep` folders. [`legal/LEGAL_AND_POLICY_PACKAGE.md`](../../legal/LEGAL_AND_POLICY_PACKAGE.md) is a single draft. [`roadmap/README.md`](../../roadmap/README.md) is the phase plan; per-device roadmaps live in `devices/*/roadmap/`.

### 38. CI and repository policy

[`.github/workflows/firmware-test.yml`](../../.github/workflows/firmware-test.yml) (jobs `host-tests` and `firmware-elf-gap`), [`.github/workflows/linked-issue.yml`](../../.github/workflows/linked-issue.yml) (reusable organisation policy pinned by SHA) and [`.github/PULL_REQUEST_TEMPLATE.md`](../../.github/PULL_REQUEST_TEMPLATE.md). Job detail is in [EXECUTION-FLOW.md](EXECUTION-FLOW.md#build-test-and-release-flow-through-the-allowlisted-workflows).

### 39. Agent and process standards

Generated agent scaffolding and repository rules: role files in [`.ai/`](../../.ai/architect.md) (architect, backend, docs, frontend, performance, planner, release, reviewer, security, testing), workflow [`ORCHESTRATION.md`](../../ORCHESTRATION.md) and [`MODES.md`](../../MODES.md), [`HANDOFF.md`](../../HANDOFF.md), a decision log [`MEMORY.md`](../../MEMORY.md) whose decisions table records "None recorded yet", [`TASKS.md`](../../TASKS.md), and standards [`QUALITY.md`](../../QUALITY.md), [`TESTING.md`](../../TESTING.md), [`VERIFY.md`](../../VERIFY.md) and [`SECURITY-STANDARDS.md`](../../SECURITY-STANDARDS.md). The rule "whoever implements does not approve" ([`CLAUDE.md`](../../CLAUDE.md)) agrees with ADR-205 and register V1034.

### 40. Root reports and status documents

Generated reports ([`VERIFICATION_REPORT.md`](../../VERIFICATION_REPORT.md) from `run_all_checks.py`, [`L3_VERIFICATION_REPORT.md`](../../L3_VERIFICATION_REPORT.md) from the L3 runner, [`L2_SIMULATION_REPORT.md`](../../L2_SIMULATION_REPORT.md)) and hand-written status documents ([`SIMULATION_AND_COMPLIANCE_REPORT.md`](../../SIMULATION_AND_COMPLIANCE_REPORT.md), [`PRODUCT_MATURITY_ROADMAP.md`](../../PRODUCT_MATURITY_ROADMAP.md), [`TODO.md`](../../TODO.md) titled "Production Readiness TODO"). They are evidence records under ADR-208 and claims under EI16; see [DATA-FLOW.md](DATA-FLOW.md#provenance-and-evidence-records-produced).

## Extension points

- **New device or tier.** Add a branch in [`firmware/build-system/CMakeLists.txt`](../../firmware/build-system/CMakeLists.txt) (`EOS_DEVICE`, tier cache variables), an entry in the `DEVICES` table of [`firmware/build-system/eos_release.py`](../../firmware/build-system/eos_release.py), and a `device_type_t` value in [`firmware/shared/provisioning/provisioning.h`](../../firmware/shared/provisioning/provisioning.h).
- **New host test tree.** Add a matrix entry with `source` and `expected_tests` in [`.github/workflows/firmware-test.yml`](../../.github/workflows/firmware-test.yml); the job fails if the test count changes without updating the entry.
- **New sensor record type.** Extend `sensor_type_t` in [`firmware/shared/data-buffer/data_buffer.h`](../../firmware/shared/data-buffer/data_buffer.h).
- **New supervised thread.** Call `crash_register_thread` with a timeout and `crash_thread_kick` in the loop ([`firmware/shared/crash-recovery/crash_recovery.h`](../../firmware/shared/crash-recovery/crash_recovery.h)).
- **New web feature.** Add tables in [`apps/web/drizzle/schema.ts`](../../apps/web/drizzle/schema.ts), helpers in [`apps/web/server/db.ts`](../../apps/web/server/db.ts) and procedures in [`apps/web/server/routers.ts`](../../apps/web/server/routers.ts) (the template's "build loop" in [`apps/web/README.md`](../../apps/web/README.md)).
- **New L3 suite.** Add an entry to `SUITES` in [`prototype/test-runner/run_l3_verification.py`](../../prototype/test-runner/run_l3_verification.py).
- **New L1 check.** Add a tuple to the check list in [`verification/run_all_checks.py`](../../verification/run_all_checks.py).

## Current state

- The shared firmware modules have C sources and headers, but the only target that lists them ([`firmware/build-system/CMakeLists.txt`](../../firmware/build-system/CMakeLists.txt)) stops with a fatal error unless `NRF5_SDK_PATH` is set, and CI does not set it. Their host-side check is the constants guard ([`firmware/shared/tests/CMakeLists.txt`](../../firmware/shared/tests/CMakeLists.txt)).
- [`firmware/shared/README.md`](../../firmware/shared/README.md) lists ten modules, including Sensor Drivers and TFLite Runtime, and names eBuild as the build system; `firmware/shared/sensor-drivers/` and `firmware/shared/tflite-runtime/` hold only `.gitkeep`, and no eBuild invocation exists in the repository.
- The sketches include `spo2_algorithm.h`, `bp_algorithm.h` and `sensor_fusion.h`, which are not in [`firmware/shared/health-algorithms/`](../../firmware/shared/health-algorithms), and per-device sensor and BLE service headers that are not in the repository.
- `eeg_filter.c`, `gps_nmea.c` and `health_band.h` exist in two trees with identical content: [`devices/health-band-neuro/firmware/`](../../devices/health-band-neuro/firmware) and [`firmware/health-band-neuro/`](../../firmware/health-band-neuro). A CMake comment names the devices tree as maintained; no document does.
- The only physical-output path is the TENS controller (subsystem 16); its command source, the band BLE service, is not in the repository.
- The web app's device data is generated by the simulator; no component receives data from a device, and no app in `apps/` contains device-link code.
- No subsystem produces a device image; the host-built C code is the HEALTH-BAND Neuro DSP code (two test trees) and the constants guard.

## Target state (v10.2.1)

- **Domain-package boundary.** eos-health keeps the health-domain logic and the evidence for a specific intended use; it inherits no clinical suitability (catalog cluster "Domain packages"; register V1029; `architecture.md` §2).
- **Component boundary with eFirmware and eBoot.** The OTA manager, image header and release packaging are replaced by, or become thin adapters to, the eFirmware update agent and the eBoot image format (adoption map; EC09, EC16; ADR-205; ADR-207 decision 7).
- **Hardware boundary.** Device board facts move to, or are derived from, ePhysicalAI-PCB-Hardware-Designs (ADR-206 decision 1; EI34). eos-health keeps device application requirements.
- **Physical output.** The TENS controller is a Z0 output owner with function-specific protection; requests reach it only through the authorised path (ADR-207 decision 2; flow F02, flow F03; register H09, V1021).
- **Models.** Any on-device model is an EC11 bundle admitted by eAI (ADR-207 decision 4; register V1015).
- **Status and error codes.** Runtime components publish stable namespaced status and error codes (EC17; home is open decision OD-4).
- **Integration path.** How the device firmware relates to eos L2 to L5 owners, and which release scope applies, is decided under EI31.
- **Owners.** Each component has a named primary owner before G0 (`architecture.md` §11, G0 row; OD-7).

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| The shared firmware README describes modules and a build system that the repository does not contain | [`firmware/shared/README.md`](../../firmware/shared/README.md) module index; `firmware/shared/sensor-drivers/.gitkeep`, `firmware/shared/tflite-runtime/.gitkeep`, `firmware/shared/ebuild/.gitkeep` | EI16 ([.github#57](https://github.com/embeddedos-org/.github/issues/57)) |
| OTA, image header and update manifest are repository-local instead of going through eFirmware and eBoot | [`firmware/shared/ota/ota_manager.h`](../../firmware/shared/ota/ota_manager.h); `add_mcuboot_header` and `create_ota_package` in [`firmware/build-system/eos_release.py`](../../firmware/build-system/eos_release.py) | [eos-health#106](https://github.com/embeddedos-org/eos-health/issues/106) |
| The OpenAPI REST paths are not implemented by any server in the repository; the web server exposes tRPC procedures instead | [`api/openapi/eos-health-api.yaml`](../../api/openapi/eos-health-api.yaml) paths such as `/heart-rate`; [`apps/web/server/routers.ts`](../../apps/web/server/routers.ts) | [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117) (server and OAuth URLs in the spec: [#95](https://github.com/embeddedos-org/eos-health/issues/95)) |
| Duplicate copies of the HEALTH-BAND Neuro EEG filter, GPS NMEA and header, each with its own test tree; only a CMake comment names the maintained copy | `devices/health-band-neuro/firmware/src/eeg/eeg_filter.c` and `firmware/health-band-neuro/src/eeg/eeg_filter.c`; same for `src/gps/gps_nmea.c` and `health_band.h`; [`firmware/health-band-neuro/tests/CMakeLists.txt`](../../firmware/health-band-neuro/tests/CMakeLists.txt) comment | [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117) |
| No component owner is recorded | No `CODEOWNERS` file | [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117) |
| Sensor fusion calls an on-device TensorFlow Lite Micro inference hook, but there is no model bundle, no runtime and no admission path; the design does not say whether a domain MCU model must be an EC11 bundle admitted by eAI | `tflite_run_inference` in [`firmware/shared/health-algorithms/sensor-fusion/sensor_fusion.c`](../../firmware/shared/health-algorithms/sensor-fusion/sensor_fusion.c); `firmware/shared/tflite-runtime/.gitkeep`; EC11 row; register V1015; EI31 acceptance names EC10, EC17, EC18 only | tracked in [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117) |
| Factory calibration, bring-up and environmental-test tooling has no home in the design: register HW30 and V1022 place board test, fixture, calibration and factory trace with ePhysicalAI-PCB-Hardware-Designs, EoSim and eSec, and the design does not say whether domain-specific sensor calibration stays with a domain package | [`prototype/hardware-l3/`](../../prototype/hardware-l3) (bring-up, calibration with `CalibrationDB`, environmental logger); register HW30, V1022; [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117) covers only the J-Link and factory-test programming paths | tracked in [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117) |
