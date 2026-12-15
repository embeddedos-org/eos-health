# eos-health: Data flow

- Status: Proposed
- Last verified against: main at c258468
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

The repository holds no real patient or participant data; the README forbids committing it ([`README.md`](../../README.md), section "Contributing"). All live data paths below run on simulated or synthetic data, or are firmware code that has not run on a device.

## Data objects and formats

No cross-repository format in the contract index (EC01 to EC19) is produced or consumed by eos-health today. The formats below are repository-local.

| Data object | Format | Defined in | Cross-repository contract |
| --- | --- | --- | --- |
| Sensor record | Typed record (`sensor_type_t`, flags, payload, `timestamp_ms`) in a ring buffer with a packed header `data_buf_header_t` | [`firmware/shared/data-buffer/data_buffer.h`](../../firmware/shared/data-buffer/data_buffer.h) | None today. EC10 (observation) and EC18 (time) are the org envelopes for runtime observations |
| Algorithm result packet | Packed C struct `eos_algo_result_t` (timestamp, heart rate, HRV, SpO2, stress, sleep stage, AFib flag, blood pressure, HbA1c estimate, battery, flags) | [`firmware/shared/ble-stack/ble_manager.h`](../../firmware/shared/ble-stack/ble_manager.h) | None today |
| Crash record and log | `crash_type_t` plus registers and uptime; stored in a flash partition | [`firmware/shared/crash-recovery/crash_recovery.h`](../../firmware/shared/crash-recovery/crash_recovery.h), [`firmware/shared/crash-recovery/crash_recovery.c`](../../firmware/shared/crash-recovery/crash_recovery.c) | None today. EC17 (status and error) is the org target |
| Provisioning record | Packed struct with serial, device type, calibration and OTA verification public key | [`firmware/shared/provisioning/provisioning.h`](../../firmware/shared/provisioning/provisioning.h) | None today |
| Firmware image and update package | Binary with a 32-byte MCUboot-style header; JSON "SUIT-style" manifest with SHA-256 digest, optional Ed25519 signature field and `eos-metadata`; zip bundle; generated `RELEASE_NOTES.md` | `add_mcuboot_header`, `create_ota_package`, `write_release_notes` in [`firmware/build-system/eos_release.py`](../../firmware/build-system/eos_release.py) | Not EC16 (firmware image format) or EC07 (component release) |
| Web app records | MySQL tables `users`, `devices`, `health_readings`, `ecg_sessions`, `breath_tests`, `tens_sessions`, `semg_gestures`, `vault_files`, `firmware_versions` | [`apps/web/drizzle/schema.ts`](../../apps/web/drizzle/schema.ts), migrations in [`apps/web/drizzle/`](../../apps/web/drizzle) | None |
| Simulator stream | WebSocket JSON `{ type: "health" or "ecg" or "status", payload }` | [`apps/web/server/simulation.ts`](../../apps/web/server/simulation.ts) | None |
| REST API resources | OpenAPI 3.1 schemas (heart rate, HRV, SpO2, ECG, blood pressure, HbA1c, glucose, biomarkers, sleep, activity, recovery, stress, webhooks) | [`api/openapi/eos-health-api.yaml`](../../api/openapi/eos-health-api.yaml) | None |
| Verification and simulation reports | Markdown and JSON | [`VERIFICATION_REPORT.md`](../../VERIFICATION_REPORT.md), [`L3_VERIFICATION_REPORT.md`](../../L3_VERIFICATION_REPORT.md), [`L2_SIMULATION_REPORT.md`](../../L2_SIMULATION_REPORT.md), `simulation/ebuild/results/*.json`, `prototype/test-runner/reports/*`, [`verification/corner_case_report.json`](../../verification/corner_case_report.json) | Not EC06 (test receipt) |
| Clinical analysis output | JSON and PNG from synthetic `--demo` data | `clinical/analysis/results/*` written by [`clinical/analysis/clinical_analysis_pipeline.py`](../../clinical/analysis/clinical_analysis_pipeline.py) | None; the README states these are demo output, not device measurements ([`README.md`](../../README.md)) |
| Factory test report | JSON | [`firmware/shared/factory-test/factory_reports/demo_report_1780439884.json`](../../firmware/shared/factory-test/factory_reports/demo_report_1780439884.json) from `--demo` mode | None |

## Flow diagram

Current state. Dashed edges are planned and not implemented end to end (the README's "Planned data flow").

```mermaid
flowchart LR
  subgraph Device["Device firmware (not run on hardware)"]
    SENS["Sensors (drivers absent)"]
    ALG["health-algorithms"]
    BUF["data-buffer (flash ring)"]
    BLEM["ble-stack notifications"]
    SENS -.-> ALG
    ALG --> BUF
    ALG --> BLEM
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
  HUB -. "planned" .-> TRPC
  subgraph Eng["Engineering data"]
    REL["eos_release.py"]
    PKG["image + JSON manifest + zip"]
    RPT["Markdown and JSON reports"]
    REL --> PKG
  end
  PKG -. "planned OTA over BLE" .-> BLEM
```

## Persistence

| Store | Where | Evidence |
| --- | --- | --- |
| Sensor ring buffer in a flash partition | Device | Zephyr `flash_area_open` in [`firmware/shared/data-buffer/data_buffer.c`](../../firmware/shared/data-buffer/data_buffer.c); not run on a device |
| Crash log in a flash partition | Device | [`firmware/shared/crash-recovery/crash_recovery.c`](../../firmware/shared/crash-recovery/crash_recovery.c); not run on a device |
| Provisioning record | Device | [`firmware/shared/provisioning/provisioning.c`](../../firmware/shared/provisioning/provisioning.c); not run on a device |
| Relational data | MySQL at `DATABASE_URL` | [`apps/web/drizzle.config.ts`](../../apps/web/drizzle.config.ts), [`apps/web/server/db.ts`](../../apps/web/server/db.ts) |
| Uploaded files | Object storage reached through the forge storage API | [`apps/web/server/storage.ts`](../../apps/web/server/storage.ts) |
| Release outputs | `firmware/releases/` and `firmware/build/` directories created by the release script (`firmware/build/` is ignored by `.gitignore`) | [`firmware/build-system/eos_release.py`](../../firmware/build-system/eos_release.py) |
| Reports and generated results | Committed to the repository | Paths in the table above |

## Provenance and evidence records produced

- **ADR-205 (separate evidence, generation, signing).** The release script both builds and signs in one local run; there is no separate release-signing authority, no provenance attestation and no SBOM in the repository.
- **ADR-208 (typed evidence).** No record carries the EC06 receipt fields (fixture and run IDs, exact inputs, tool versions, required or advisory, artifact digests, environment). The repository's own rule file defines `PASS`, `FAIL`, `NOT RUN` and `UNKNOWN` ([`VERIFY.md`](../../VERIFY.md)), but the report writers use pass and fail only. The L3 runner records simulated suites as passed in a report whose mode line says "HIL Simulation (physical hardware pending)" ([`prototype/test-runner/run_l3_verification.py`](../../prototype/test-runner/run_l3_verification.py), [`L3_VERIFICATION_REPORT.md`](../../L3_VERIFICATION_REPORT.md)).
- **CI.** The host-test job reports through GitHub Actions logs only; it uploads no artifact ([`.github/workflows/firmware-test.yml`](../../.github/workflows/firmware-test.yml)).

## Current state

- Device data structures exist in C, but no device has produced data; sensor drivers are absent (`firmware/shared/sensor-drivers/.gitkeep`).
- The web app persists user-entered and simulator-derived readings in MySQL and files in object storage.
- Generated reports and demo outputs are committed to the repository rather than kept in an evidence store.

## Target state (v10.2.1)

- Test and verification results are emitted as EC06 receipts that distinguish pass, fail, blocked, not run, unsupported and cancelled, required versus advisory, and expected versus unexpected timeout (ADR-208 decision 2).
- Simulation and evidence-mode results are recorded in the simulation dimension only and never as hardware evidence (ADR-208 decisions 1 and 3).
- Evidence lives in CI artifacts with set retention and quota, and release evidence is attached to signed releases (EI18; `architecture.md` §11 "Evidence store").
- Firmware images and update manifests use the EC16 image format and the EC09 installation transaction owned by eBoot and eFirmware (adoption map).
- Public claims are generated from evidence: target, operation, version, date, limitation and status (EI16; `architecture.md` §11 "Public claims").

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| Reports are not EC06 receipts, and simulated L3 suites are summarised as passed, which ADR-208 does not allow as hardware evidence | [`prototype/test-runner/run_l3_verification.py`](../../prototype/test-runner/run_l3_verification.py) (fixed simulated outcomes in the OTA test list, lines 143 to 147); [`L3_VERIFICATION_REPORT.md`](../../L3_VERIFICATION_REPORT.md) "ALL SUITES PASSED" | [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117) |
| `VERIFICATION_REPORT.md` is regenerated with fixed narrative text (counts and conclusions that are not computed from the run) | [`verification/run_all_checks.py`](../../verification/run_all_checks.py), report template section ending "The designs are ready to proceed" | EI16 ([.github#57](https://github.com/embeddedos-org/.github/issues/57)) |
| Generated results and demo outputs are committed instead of kept in an evidence store with retention | `simulation/ebuild/results/*.json`, `clinical/analysis/results/*`, `prototype/test-runner/reports/*`, `firmware/shared/factory-test/factory_reports/*` | EI18 ([.github#58](https://github.com/embeddedos-org/.github/issues/58)) |
| The release script writes "Production release" into generated release notes | [`firmware/build-system/eos_release.py`](../../firmware/build-system/eos_release.py) line 301 | EI16 ([.github#57](https://github.com/embeddedos-org/.github/issues/57)) |
| Device data formats have no mapping to the org observation, time and status envelopes; the design does not say whether an L10 domain device on a third-party RTOS must use EC10, EC17 and EC18 | [`firmware/shared/data-buffer/data_buffer.h`](../../firmware/shared/data-buffer/data_buffer.h); [`firmware/shared/ble-stack/ble_manager.h`](../../firmware/shared/ble-stack/ble_manager.h); contract index rows EC10, EC17, EC18 | [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117) |
