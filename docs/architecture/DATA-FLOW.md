# eos-health: Data flow

- Status: Proposed
- Last verified against: main at c258468
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

The repository holds no real patient or participant data; the README forbids committing it ([`README.md`](../../README.md), section "Contributing"). All live data paths below run on simulated or synthetic data, or are firmware code that has not run on a device.

## Data objects and formats

No cross-repository format in the contract index (EC01 to EC19) is produced or consumed by eos-health today. The formats below are repository-local; the last column names the contract that would carry the object if the domain package joined the organisation flow (EI31 decides whether it must).

### Device formats (firmware)

| Data object | Format | Defined in | Organisation contract |
| --- | --- | --- | --- |
| Sensor record | `sensor_type_t` code (`0x01` ECG to `0x10` summary), flags (`CRITICAL`, `ALERT`, `COMPRESSED`), payload and a 32-bit `timestamp_ms`; ring of records behind a packed header `data_buf_header_t` (magic, write and read offsets, record count, bytes used) | [`firmware/shared/data-buffer/data_buffer.h`](../../firmware/shared/data-buffer/data_buffer.h) | EC10 observation; EC18 time (clock source, epoch, wrap) |
| Algorithm result packet | Packed `eos_algo_result_t`: `timestamp_ms`, heart rate (BPM x 10), HRV RMSSD (ms x 10), SpO2 %, stress 0 to 100, sleep stage 0 to 3, AFib flag, systolic and diastolic (mmHg x 10), HbA1c estimate (% x 100), battery %, flags (bit 0 alert, bit 1 critical) | [`firmware/shared/ble-stack/ble_manager.h`](../../firmware/shared/ble-stack/ble_manager.h) | EC10 observation |
| Raw waveform notifications | `int16_t` ECG samples and `uint32_t` PPG samples per GATT notification | `ble_notify_ecg`, `ble_notify_ppg` in [`firmware/shared/ble-stack/ble_manager.c`](../../firmware/shared/ble-stack/ble_manager.c) | EC10; EC19 does not apply (not a media buffer) |
| ECG result | `eos_ecg_result_t` (heart rate, HRV RMSSD, SDNN, pNN50, AFib flag, signal quality 0 to 100, lead-off flag), read by fusion through `ecg_get_result()` | [`firmware/shared/health-algorithms/ecg/ecg_algorithm.h`](../../firmware/shared/health-algorithms/ecg/ecg_algorithm.h) | Internal |
| Fusion result | `eos_fusion_result_t` (health score, sleep stage, stress, activity, steps, calories, up to 8 alerts) built from a 24-feature vector | [`firmware/shared/health-algorithms/sensor-fusion/sensor_fusion.c`](../../firmware/shared/health-algorithms/sensor-fusion/sensor_fusion.c) | EC10; EC11 if a model is used |
| TENS command | `tens_command_t` (mode, frequency Hz, intensity mA, duration s) through `tens_msgq` | [`firmware/health-band-neuro/algorithms/tens_controller.c`](../../firmware/health-band-neuro/algorithms/tens_controller.c), [`firmware/health-band-neuro/src/main/main.c`](../../firmware/health-band-neuro/src/main/main.c) | EC10 request and result (flow F09, flow F10) |
| OTA status | `OTA_STATUS_*` and `OTA_ERR_*` bytes, progress percent, retransmit offset over BLE | [`firmware/shared/ota/ota_manager.h`](../../firmware/shared/ota/ota_manager.h), [`firmware/shared/ble-stack/ble_manager.h`](../../firmware/shared/ble-stack/ble_manager.h) | EC09 installation result; EC17 status |
| Crash record and log | `crash_type_t`, PC, LR, SP, uptime; 8-entry log with crash count and safe-boot count | [`firmware/shared/crash-recovery/crash_recovery.h`](../../firmware/shared/crash-recovery/crash_recovery.h), [`firmware/shared/crash-recovery/crash_recovery.c`](../../firmware/shared/crash-recovery/crash_recovery.c) | EC17 status and error |
| Provisioning record | Packed `prov_data_t` with serial, `device_type_t`, `prov_calibration_t` (for example `ecg_gain`, `glucose_slope`) and OTA verification public key | [`firmware/shared/provisioning/provisioning.h`](../../firmware/shared/provisioning/provisioning.h) | EC09 programming request (factory); enrolment is eSec (flow F27) |
| DSP results | `hbn_result_t`, EEG band power, `eeg_mental_state_t`, sEMG gesture, HRV metrics, GPS fix, fall flag | [`devices/health-band-neuro/firmware/include/health_band.h`](../../devices/health-band-neuro/firmware/include/health_band.h) | Internal |

### Engineering formats

| Data object | Format | Defined in | Organisation contract |
| --- | --- | --- | --- |
| Device build configuration | INI-style `ebuild.config` (target, toolchain, RTOS, features) | [`devices/health-ring/firmware/ebuild.config`](../../devices/health-ring/firmware/ebuild.config), [`devices/health-lab/firmware/ebuild.config`](../../devices/health-lab/firmware/ebuild.config) | Not EC01 (product intent envelope); read by no tool |
| Firmware image and update package | Binary with a 32-byte MCUboot-style header; JSON "SUIT-style" manifest (`suit-manifest-version`, sequence number from the clock, component identifier `eos/<device>/<tier>`, SHA-256 digest, optional Ed25519 signature, `eos-metadata` with device, tier, version, build time, `min-battery-pct` 20, `rollback-on-failure`); zip bundle; `RELEASE_NOTES.md` | `add_mcuboot_header`, `create_ota_package`, `write_release_notes` in [`firmware/build-system/eos_release.py`](../../firmware/build-system/eos_release.py) | Not EC16 (image format) or EC07 (component release) |
| Factory and bring-up records | Station report JSON; bring-up result JSON; PPK II current profile CSV; QR label JSON | [`firmware/shared/factory-test/eos_factory_test.py`](../../firmware/shared/factory-test/eos_factory_test.py), [`prototype/hardware-l3/bringup/eos_bringup.py`](../../prototype/hardware-l3/bringup/eos_bringup.py) | EC09 programming result; HW30 factory trace |
| Calibration records | SQLite `calibration.db` (created at run time) and calibration JSON written over a BLE characteristic | `CalibrationDB`, `BLECalibrator` in [`prototype/hardware-l3/calibration/factory_calibration.py`](../../prototype/hardware-l3/calibration/factory_calibration.py) | V1022 factory traceability |
| Environmental test log | JSON | [`prototype/hardware-l3/environmental/env_test_logger.py`](../../prototype/hardware-l3/environmental/env_test_logger.py) | EC06 test receipt |
| Verification and simulation reports | Markdown and JSON | [`VERIFICATION_REPORT.md`](../../VERIFICATION_REPORT.md), [`L3_VERIFICATION_REPORT.md`](../../L3_VERIFICATION_REPORT.md), [`L2_SIMULATION_REPORT.md`](../../L2_SIMULATION_REPORT.md), `simulation/ebuild/results/*.json`, `prototype/test-runner/reports/*`, [`verification/corner_case_report.json`](../../verification/corner_case_report.json) | Not EC06 (test receipt) |
| Clinical analysis output | JSON and PNG from synthetic `--demo` data | `clinical/analysis/results/*` written by [`clinical/analysis/clinical_analysis_pipeline.py`](../../clinical/analysis/clinical_analysis_pipeline.py) | None; the README states these are demo output, not device measurements ([`README.md`](../../README.md)) |
| SBOM document | Hand-written CycloneDX 1.5 JSON, 12 components | [`regulatory/sbom/CYCLONEDX_SBOM.json`](../../regulatory/sbom/CYCLONEDX_SBOM.json) | EC07 SBOM field; not generated from a build |

### Web and API formats

| Data object | Format | Defined in | Organisation contract |
| --- | --- | --- | --- |
| Web app records | MySQL tables `users` (role `user` or `admin`), `devices` (types HEALTH-KEY ULTRA and HEALTH-BAND Neuro only), `health_readings`, `ecg_sessions`, `breath_tests`, `tens_sessions`, `semg_gestures`, `vault_files`, `firmware_versions` (version, release notes, download URL, `isLatest`) | [`apps/web/drizzle/schema.ts`](../../apps/web/drizzle/schema.ts), migrations `apps/web/drizzle/000*.sql` | None (EI29 lists domain-package outputs) |
| Simulator stream | WebSocket JSON `{ type, payload }`: `health` every 1 s, `ecg` chunks of 12 samples every 50 ms (250 Hz), `status` every 5 s (device type, firmware version, TENS state), `breathResult`; inbound `setDevice`, `triggerBreathTest`, `setTENS` change simulated state only | [`apps/web/server/simulation.ts`](../../apps/web/server/simulation.ts) | None |
| tRPC payloads | `superjson`-encoded procedure input and output validated with `zod` (for example `tens.saveSession` bounds pulse width 50 to 500 us, frequency 1 to 150 Hz, amplitude 0 to 80 mA) | [`apps/web/server/routers.ts`](../../apps/web/server/routers.ts) | None |
| REST API resources | OpenAPI 3.1 schemas (heart rate, HRV, SpO2, ECG, blood pressure, HbA1c, glucose, biomarkers, sleep, activity, recovery, stress, devices, webhooks) | [`api/openapi/eos-health-api.yaml`](../../api/openapi/eos-health-api.yaml) | None (EI29) |

## Flow diagram

Current state. Dashed edges are planned and not implemented end to end (the README's "Planned data flow").

```mermaid
flowchart LR
  subgraph Device["Device firmware (not run on hardware)"]
    SENS["Sensors (drivers absent)"]
    ALG["health-algorithms and fusion"]
    BUF["data-buffer (flash ring)"]
    BLEM["ble-stack notifications"]
    TENSC["TENS controller (band)"]
    SENS -.-> ALG
    ALG --> BLEM
    BLEM -->|"no peer: store"| BUF
    BUF -->|"sync callback"| BLEM
  end
  HUB["Single Health Hub (spec only)"]
  subgraph WebApp["apps/web"]
    SIMG["simulation.ts generator"]
    WS["WebSocket /api/ws/simulate"]
    CL["React client"]
    TRPC["tRPC /api/trpc"]
    DB[("MySQL via Drizzle")]
    OBJ[("Object storage via forge presigned URL")]
    SIMG --> WS --> CL
    CL --> TRPC --> DB
    TRPC --> OBJ
  end
  BLEM -. "planned BLE GATT" .-> HUB
  HUB -. "planned TENS command" .-> TENSC
  HUB -. "planned" .-> TRPC
  subgraph Eng["Engineering data"]
    REL["eos_release.py"]
    PKG["image + JSON manifest + zip"]
    FAC["bring-up, calibration, factory test"]
    RPT["Markdown, JSON, SQLite, CSV records"]
    REL --> PKG
    FAC --> RPT
  end
  PKG -. "planned OTA over BLE" .-> BLEM
```

## Flow-matrix participation

The [flow matrix](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/baseline/flow-matrix.csv) assumes a device (Z0), a gateway (Z1 to Z4) and an optional site or cloud (Z6). eos-health has no gateway: its planned peer is a phone app (spec only) and its cloud element is the web app. The rows below are the ones the repository touches; "Status" says whether a mechanism exists at c258468. Zone placement of the phone app and the web app is not decided by the design (EI30).

| Flow | Source to destination | eos-health element | Required authority or constraint | Negative acceptance | Status |
| --- | --- | --- | --- | --- | --- |
| flow F01 | Z0 capture to Z0 control | Sensor threads to algorithm threads in `firmware/*/src/main/main.c`; calibration from `provisioning_get_calibration()` | Validated sample, calibration, clock | Reject invalid or stale; protective fallback | Partial: code path written, sensor layer absent, not run |
| flow F02 | Z0 control to Z0 output driver | `tens_run_session` to `band_sensors_tens_*` | Single output owner; limits and protection | Deny other bus masters; watchdog and fault test | Partial: `tens_controller.c` is the only caller; limits in code; not run; no fault test |
| flow F03 | Z0 protection to Z0 output stage | TENS H-bridge stage (hardware not in the repository) | Function-specific independent protection and override | Common-cause and stop or fallback test | Not implemented: no board design for the band; [`devices/health-band-neuro/hardware/ee/README.md`](../../devices/health-band-neuro/hardware/ee/README.md) is prose |
| flow F04 | Z0 capture to Z3 inference worker | Fusion feature vector to `tflite_run_inference` | Scope, lifetime, no write to controller memory | Deny invalid handles and stale completion | Not applicable today: inference would run in-process on the MCU; runtime absent |
| flow F05 | Z0 device publisher to Z2 broker or eventd | BLE notifications and data-buffer sync to the phone | ACL, schema, epoch, freshness | Broker loss, duplicate, malformed event | Not implemented: BLE GATT to a phone, no broker and no EC10 envelope |
| flow F09 | Z2 deviced to Z0 controller ingress | TENS command arriving over BLE into `tens_msgq` | Receiver auth, epoch, lease, expected mode and limits | Wrong sender or epoch, replay, stale, out of bounds | Partial: local limit checks exist; there is no Z2 sender; the band BLE service is absent |
| flow F10 | Z0 controller to Z2 deviced | TENS session result (log lines only) | Request ID, epoch, actual status and feedback | Unknown after reboot, reconcile actual state | Not implemented |
| flow F17 | Authorised producer to Z1 auditd | Crash log, factory and calibration records | Correlation IDs, bounded redacted record | Deny deletion and unbounded log pressure | Not implemented: local records only |
| flow F18 | Z1 authorised operator to Z4 updated | OTA start from the phone (planned) | Exact manifest, maintenance role and mode, expiry | Ordinary workflow or agent cannot activate | Not implemented; target is eFirmware ([eos-health#106](https://github.com/embeddedos-org/eos-health/issues/106)) |
| flow F19 | Z6 artifact service to Z4 updated | `firmware_versions.downloadUrl` and `devices.getLatestFirmware` in the web app; release zip | Verified metadata, digest, size and trust epoch | Wrong signer, corrupt or expired package | Not implemented as designed: the table stores a URL and version only; the artifact service is the release signer's (flow F25) |
| flow F20, flow F21 | Z4 updated to and from Z0 boot and update path | `ota_write_chunk`, `boot_request_upgrade(BOOT_UPGRADE_TEST)`, `ota_confirm_image` | Independent verification, compatible safe maintenance state; actual slot, version and trial result | Interruption, denied mode, wrong board; restart or failure reconciled | Partial: repository-local OTA over MCUboot test-and-confirm, not run; target eFirmware and eBoot (EC09, EC16) |
| flow F22, flow F23 | Z6 fleet to and from Z2 local management | Web app and planned hub upload | Site identity, version, no physical authority; redacted approved summaries | Cross-site denied; WAN outage and tenant leakage | Not implemented: no device data reaches the web app |
| flow F24 | Z5 CI to Z5 independent signer | CI host tests; local release script | Source digest, tests, role separation | Unapproved candidate rejected; no key export | Not implemented: build and signing happen in one local script |
| flow F25 | Z5 independent signer to Z6 artifact service | Release zip written to `firmware/releases/` | Signed manifest and actual artifact digest | Consumer verification failure | Not implemented: no release exists |
| flow F27 | Z4 factory role to Z1 enrolment | `provisioning_write`, `provisioning_gatt_write`, `step_provisioning` in bring-up | Device identity, approved lifecycle state, audit | Duplicate or unauthorised enrolment | Not implemented as designed: repository-local record, no enrolment service |
| flow F28 to flow F34 | Forbidden flows | See [SECURITY-ARCHITECTURE.md](SECURITY-ARCHITECTURE.md#controls-the-design-requires) | DENY | Negative tests per row | Required controls; not tested |

Flows F06 to F08, F11 to F16 and F26 are gateway, agent, media and enterprise flows that no eos-health element takes part in.

## Persistence

| Store | Where | Evidence |
| --- | --- | --- |
| Sensor ring buffer | Device flash, `data_buffer_partition` (44 KB) | [`firmware/shared/data-buffer/data_buffer.c`](../../firmware/shared/data-buffer/data_buffer.c), [`firmware/shared/data-buffer/tests/app.overlay`](../../firmware/shared/data-buffer/tests/app.overlay); not run on a device |
| Crash log | Device flash, `crash_log_partition` | [`firmware/shared/crash-recovery/crash_recovery.c`](../../firmware/shared/crash-recovery/crash_recovery.c); not run on a device |
| Provisioning record | Device flash, `provisioning_partition` | [`firmware/shared/provisioning/provisioning.c`](../../firmware/shared/provisioning/provisioning.c); not run on a device |
| Secondary image slot | Device flash, `slot1_partition` | [`firmware/shared/ota/ota_manager.c`](../../firmware/shared/ota/ota_manager.c) |
| BLE bonding state | Zephyr settings | `settings_load()` in [`firmware/shared/ble-stack/ble_manager.c`](../../firmware/shared/ble-stack/ble_manager.c) |
| Relational data | MySQL at `DATABASE_URL` | [`apps/web/drizzle.config.ts`](../../apps/web/drizzle.config.ts), [`apps/web/server/db.ts`](../../apps/web/server/db.ts) |
| Uploaded files | Object storage reached through the forge storage API | [`apps/web/server/storage.ts`](../../apps/web/server/storage.ts) |
| Calibration database | SQLite file created at run time | [`prototype/hardware-l3/calibration/factory_calibration.py`](../../prototype/hardware-l3/calibration/factory_calibration.py) |
| Release outputs | `firmware/releases/` and `firmware/build/` (`firmware/build/` is ignored by `.gitignore`) | [`firmware/build-system/eos_release.py`](../../firmware/build-system/eos_release.py) |
| Reports and generated results | Committed to the repository | Paths in the tables above |

## Provenance and evidence records produced

- **ADR-205 (separate evidence, generation, signing).** The release script both builds and signs in one local run; there is no separate release-signing authority, no provenance attestation and no SBOM generated from a build. The committed CycloneDX file names a generator, `eos-sbom-generator` 1.0.0, that is not in the repository.
- **ADR-208 (typed evidence).** No record carries the EC06 receipt fields (fixture and run IDs, exact inputs, tool versions, required or advisory, artifact digests, environment). The repository's own rule file defines `PASS`, `FAIL`, `NOT RUN` and `UNKNOWN` ([`VERIFY.md`](../../VERIFY.md)), but the report writers use pass and fail only. The L3 runner records simulated suites as passed in a report whose mode line says "HIL Simulation (physical hardware pending)" ([`prototype/test-runner/run_l3_verification.py`](../../prototype/test-runner/run_l3_verification.py), [`L3_VERIFICATION_REPORT.md`](../../L3_VERIFICATION_REPORT.md)).
- **CI.** The host-test job reports through GitHub Actions logs only; it uploads no artifact ([`.github/workflows/firmware-test.yml`](../../.github/workflows/firmware-test.yml)).
- **Health intended use.** No record states which health intended-use gate (HC0 to HC4) a result supports; all results today are HC0 at most (bench or simulation), and none is labelled so.

## Current state

- Device data structures exist in C, but no device has produced data; sensor drivers are absent (`firmware/shared/sensor-drivers/.gitkeep`).
- When no phone is connected the BLE manager writes notifications into the flash ring buffer and replays them on sync.
- The web app persists user-entered and simulator-derived readings in MySQL and files in object storage; it stores firmware version records with download URLs but serves no artifact.
- Generated reports and demo outputs are committed to the repository rather than kept in an evidence store.

## Target state (v10.2.1)

- Test and verification results are emitted as EC06 receipts that distinguish pass, fail, blocked, not run, unsupported and cancelled, required versus advisory, and expected versus unexpected timeout (ADR-208 decision 2; EI28).
- Simulation and evidence-mode results are recorded in the simulation dimension only and never as hardware evidence (ADR-208 decisions 1 and 3).
- Every result names its health intended-use gate HC0 to HC4 and carries no inherited certification (register V1029; glossary HC0-HC4).
- Evidence lives in CI artifacts with set retention and quota, and release evidence is attached to signed releases (EI18; `architecture.md` §11 "Evidence store").
- Firmware images and update manifests use the EC16 image format and the EC09 installation transaction owned by eBoot and eFirmware (adoption map); artifacts are distributed only by the release signer's artifact service (flow F19, flow F25).
- Device observations use the EC10, EC17 and EC18 envelopes if EI31 decides that domain devices must.
- Public claims are generated from evidence: target, operation, version, date, limitation and status (EI16; `architecture.md` §11 "Public claims").

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| Reports are not EC06 receipts, and simulated L3 suites are summarised as passed, which ADR-208 does not allow as hardware evidence | [`prototype/test-runner/run_l3_verification.py`](../../prototype/test-runner/run_l3_verification.py) (fixed simulated outcomes in the OTA test list, lines 143 to 147); [`L3_VERIFICATION_REPORT.md`](../../L3_VERIFICATION_REPORT.md) "ALL SUITES PASSED" | [eos-health#116](https://github.com/embeddedos-org/eos-health/issues/116); EI28 ([.github#61](https://github.com/embeddedos-org/.github/issues/61)) |
| `VERIFICATION_REPORT.md` is regenerated with fixed narrative text (counts and conclusions that are not computed from the run) | [`verification/run_all_checks.py`](../../verification/run_all_checks.py), report template section ending "The designs are ready to proceed" | EI16 ([.github#57](https://github.com/embeddedos-org/.github/issues/57)) |
| Generated results and demo outputs are committed instead of kept in an evidence store with retention | `simulation/ebuild/results/*.json`, `clinical/analysis/results/*`, `prototype/test-runner/reports/*`, `firmware/shared/factory-test/factory_reports/*` | EI18 ([.github#58](https://github.com/embeddedos-org/.github/issues/58)) |
| The release script writes "Production release" into generated release notes | [`firmware/build-system/eos_release.py`](../../firmware/build-system/eos_release.py) line 301 | EI16 ([.github#57](https://github.com/embeddedos-org/.github/issues/57)) |
| Device data formats have no mapping to the org observation, time and status envelopes; the design does not say whether an L10 domain device on a third-party RTOS must use EC10, EC17 and EC18 | [`firmware/shared/data-buffer/data_buffer.h`](../../firmware/shared/data-buffer/data_buffer.h); [`firmware/shared/ble-stack/ble_manager.h`](../../firmware/shared/ble-stack/ble_manager.h); contract index rows EC10, EC17, EC18 | [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117); EI31 ([eos-health#114](https://github.com/embeddedos-org/eos-health/issues/114)) |
| The committed CycloneDX SBOM is hand-written, names a generator that is not in the repository, and its component versions disagree with the manifests (for example Express 4.18.2 against `^4.21.2`, Drizzle ORM 0.29.0 against `^0.44.5`, nRF Connect SDK 2.6.0 against the nRF5 SDK 17.1.0 build); the gap checklist states that no SBOM exists | [`regulatory/sbom/CYCLONEDX_SBOM.json`](../../regulatory/sbom/CYCLONEDX_SBOM.json); [`apps/web/package.json`](../../apps/web/package.json); [`firmware/build-system/CMakeLists.txt`](../../firmware/build-system/CMakeLists.txt) | tracked in [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117) |
| No record or document states the health intended-use gate (HC0 to HC4) of any device or function, although the band includes electrical stimulation, an intervention | [`firmware/health-band-neuro/algorithms/tens_controller.c`](../../firmware/health-band-neuro/algorithms/tens_controller.c); [`README.md`](../../README.md) "Status"; register V1029; glossary HC0-HC4 | tracked in [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117) |
| The web app keeps a firmware-version catalogue with download URLs, an artifact-distribution role that the flow matrix gives to the independent signer's artifact service (flow F19, flow F25) and eFirmware | `firmwareVersions` in [`apps/web/drizzle/schema.ts`](../../apps/web/drizzle/schema.ts); `devices.getLatestFirmware` in [`apps/web/server/routers.ts`](../../apps/web/server/routers.ts) | tracked in [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117) |
