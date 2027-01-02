# EoS Health

Design, firmware, and documentation mono-repo for four wearable health-monitoring devices (HEALTH-KEY ULTRA, HEALTH-BAND Neuro, HEALTH-RING, HEALTH-LAB) and their companion apps.

> **Patent Pending** — HEALTH-KEY ULTRA: U.S. App. No. 64/073,334 (May 23, 2026) · HEALTH-BAND Neuro: U.S. App. No. 64/076,078 (May 27, 2026). See [Patent portfolio](#patent-portfolio).

EoS Health is developed by [Srikanth Patchava](https://github.com/srikanth-patchava) under the [EmbeddedOS (EoS) Research Foundation](https://embeddedos-org.github.io).

---

## Status

**Experimental, pre-prototype.** Nothing in this repository is a medical device, and none of it has been built as hardware, clinically tested, cleared, or certified. Do not use any code or design here for diagnosis or treatment.

| Area | State in this repository |
|---|---|
| Hardware | KiCad schematics exist for HEALTH-RING and HEALTH-LAB only. The HEALTH-KEY ULTRA and HEALTH-BAND Neuro hardware folders hold design notes and empty placeholders (schematic/PCB/BOM folders contain only `.gitkeep`). No prototype has been assembled. |
| Device firmware | Not buildable into a device image. The four `firmware/<device>/src/main/main.c` files are Zephyr application sketches that include headers which are not in the repo. `devices/health-band-neuro/firmware` refuses to configure its ELF because 19 required files (18 sources plus the linker script) were never committed; CI checks that this gap stays visible. |
| Shared firmware modules | C sources for BLE manager, OTA, power, crash recovery, data buffer, provisioning and health algorithms (ECG, SpO₂, blood pressure, glucose, sensor fusion) under `firmware/shared/`. `firmware/build-system/` lists them in an nRF5 SDK build, but CI does not build them for a target and no target build is recorded in the repo. `sensor-drivers/`, `tflite-runtime/` and `ebuild/` are empty placeholders. |
| Host unit tests | Run in CI on Ubuntu with plain gcc/CMake: HEALTH-BAND Neuro signal-processing tests (sEMG gesture, GPS NMEA, ECG/HRV, EEG filter) and a shared-constants guard. |
| Mobile app (Single Health Hub) | Specification only. `apps/mobile/` contains architecture, pairing-flow and UI documents; `src/`, `android/` and `ios/` are empty. |
| Web app | React 19 + tRPC 11 + Express 4 app in `apps/web/`, built from a Manus web-app template. Device data comes from a server-side WebSocket simulator (`server/simulation.ts`), not from real hardware. |
| Other apps | Small prototypes: Python desktop packages and a PWA for HEALTH-KEY ULTRA and HEALTH-BAND Neuro, and a HEALTH-KEY ULTRA browser extension. |
| Simulation / verification | Python models (ECG front end, PPG/SpO₂, power budget, signal integrity) and L1 static checks. These are design aids, not substitutes for bench or clinical testing. |
| Regulatory / clinical | Draft planning documents (FDA pathway notes, FCC, HIPAA, ISO 13485, IEC 60601, ISO 10993, EU MDR, IRB protocol, consent form). No submission has been made and no certification is held. |

Open gaps are tracked in [TODO.md](TODO.md) and [PRODUCT_MATURITY_ROADMAP.md](PRODUCT_MATURITY_ROADMAP.md). Note that the maturity roadmap marks some pillars "Complete" that the table above shows are not yet buildable; treat the code as the authority.

---

## The four devices

Capabilities below are **design targets** taken from each device's README and design documents. None has been measured on hardware.

| Device | Form factor | Target sensing / functions | Target MCU | Repo contents |
|---|---|---|---|---|
| [HEALTH-KEY ULTRA](devices/health-key-ultra/) | USB-C key | ECG, SpO₂, heart rate, breath alcohol, temperature, UV, IMU, USB-C pass-through | nRF52840 | Design notes, patent material, firmware sketch, browser extension, desktop/PWA prototypes |
| [HEALTH-BAND Neuro](devices/health-band-neuro/) | Wristband | sEMG gesture input, TENS, ECG, SpO₂, heart rate, breath alcohol | nRF52840 | Design notes, patent filing package, partial firmware with host tests, desktop/PWA prototypes |
| [HEALTH-RING](devices/health-ring/) | Finger ring (base and Ultra tiers) | ECG, SpO₂, HRV, sleep, cuffless blood pressure, HbA1c estimate (research) | nRF52833 / nRF52840 | KiCad schematic, eBuild config, provisional patent draft, firmware sketch |
| [HEALTH-LAB](devices/health-lab/) | Flexible biosensor patch (base and Ultra tiers) | Glucose, lactate, cortisol, electrolytes, pH (research) | nRF52833 / nRF52840 | KiCad schematic, eBuild config, provisional patent draft, firmware sketch |

Planned data flow (not implemented end to end):

```
HEALTH-KEY ULTRA ──┐
HEALTH-BAND Neuro ─┤── BLE / USB-C ──► Single Health Hub app (spec) ──► EoS Health web app
HEALTH-RING ───────┤
HEALTH-LAB ────────┘
```

---

## What is in the repository

- **Host-testable signal processing** for HEALTH-BAND Neuro: sEMG gesture classification, ECG/HRV, EEG filtering and GPS NMEA parsing, with Unity-based tests (`devices/health-band-neuro/firmware/`, `firmware/health-band-neuro/`).
- **Shared firmware modules** in `firmware/shared/`: BLE manager, OTA manager, power manager, crash recovery, ring-buffer data store, provisioning/crypto, and algorithm sources for ECG, SpO₂, blood pressure, glucose and sensor fusion. The data-buffer and provisioning modules have Zephyr ztest suites.
- **Release tooling**: `firmware/build-system/` holds a CMake build (expects the nRF5 SDK 17.1.0 via `NRF5_SDK_PATH`) and `eos_release.py` with its tests.
- **L1 verification scripts** in `verification/`: firmware syntax/structure checks, static analysis, hardware/BOM validation, and Python re-implementations of the health algorithms tested against known inputs.
- **Simulations** in `simulation/`, with results summarised in [L2_SIMULATION_REPORT.md](L2_SIMULATION_REPORT.md).
- **Prototype bring-up tooling** in `prototype/` (J-Link flashing, BLE commissioning, calibration, environmental logging, L3 test runner). It has not been used on real hardware; [L3_VERIFICATION_REPORT.md](L3_VERIFICATION_REPORT.md) was produced in simulation mode.
- **API definition and SDKs**: an OpenAPI spec ([api/openapi/eos-health-api.yaml](api/openapi/eos-health-api.yaml)) with JavaScript/TypeScript, Python and Swift client SDKs in `api/sdks/`.
- **Clinical analysis scripts** in `clinical/analysis/` (analysis pipeline with a `--demo` mode that uses synthetic data, plotting, and a Clarke error-grid test). No device has been built, so the files in `clinical/analysis/results/` are not device measurements or clinical study results; treat them as demo output.
- **Documents**: patent filings, academic paper drafts, regulatory planning, roadmaps and branding.

---

## Where it fits in EoS

eos-health is in the **domain and products** tier of the EoS repository architecture: an application-level collection of wearable-health products that builds on the lower EoS layers and is not part of the core platform's critical path. It is separate from `eos-healthd`, the system health-monitoring service in the core OS.

---

## Quick start

Requirements for the host checks: CMake 3.20+, a C compiler, and Python 3. No vendor SDK or hardware is needed.

### Host firmware unit tests (same trees as CI)

```bash
git clone https://github.com/embeddedos-org/eos-health.git
cd eos-health

# HEALTH-BAND Neuro, devices tree (4 tests)
cmake -S devices/health-band-neuro/firmware -B build/band-devices
cmake --build build/band-devices
ctest --test-dir build/band-devices --output-on-failure --no-tests=error

# HEALTH-BAND Neuro, firmware tree (2 tests)
cmake -S firmware/health-band-neuro/tests -B build/band-firmware
cmake --build build/band-firmware
ctest --test-dir build/band-firmware --output-on-failure --no-tests=error

# Shared firmware constants guard (1 test)
cmake -S firmware/shared/tests -B build/shared
cmake --build build/shared
ctest --test-dir build/shared --output-on-failure --no-tests=error
```

Configuring the devices tree prints a warning listing the 19 missing firmware files. That is expected; the host tests still build.

The CI workflow ([.github/workflows/firmware-test.yml](.github/workflows/firmware-test.yml)) runs the same three trees with Ninja and checks the exact test counts.

### L1 verification scripts

```bash
python3 verification/check_firmware_syntax.py
python3 verification/test_algorithms.py
python3 verification/static_analysis.py
python3 verification/validate_hardware.py

# Unit tests for the verification tooling itself
cd verification && python3 -m unittest test_check_firmware_syntax test_run_l2_verification \
  test_run_all_checks test_validate_hardware test_static_analysis_magic_scope
```

`python3 verification/run_all_checks.py` runs the four checks together and **overwrites** [VERIFICATION_REPORT.md](VERIFICATION_REPORT.md).

The scripts report warnings that need review; passing them does not mean the firmware builds or that any medical claim is validated.

### Web app

```bash
cd apps/web
pnpm install
pnpm dev      # development server
pnpm test     # vitest
pnpm check    # TypeScript type check
```

The server needs a database and Manus OAuth settings; see [apps/web/README.md](apps/web/README.md).

### Not available yet

- **Mobile app:** there is no app source, so there is nothing to install or run.
- **Device firmware images:** see [Status](#status). Ring and patch eBuild configs are in `devices/health-ring/firmware/ebuild.config` and `devices/health-lab/firmware/ebuild.config`. The HEALTH-BAND Neuro flashing procedure is documented in [devices/health-band-neuro/firmware/FLASHING_GUIDE.md](devices/health-band-neuro/firmware/FLASHING_GUIDE.md) for when an image exists.
- **Zephyr ztest suites** (`firmware/shared/data-buffer/tests`, `firmware/shared/provisioning/tests`) need a Zephyr installation (`ZEPHYR_BASE`); see [docs/CONTRIBUTING-zephyr.md](docs/CONTRIBUTING-zephyr.md).

---

## Repository layout

```
eos-health/
├── devices/            Per-device design notes, hardware, firmware, patent, academic, roadmap material
├── firmware/
│   ├── shared/         Shared modules (BLE, OTA, power, crash recovery, data buffer, provisioning, algorithms)
│   ├── health-*/       Per-device firmware entry points (sketches) and HEALTH-BAND Neuro algorithms/tests
│   └── build-system/   nRF5 SDK CMake build and release tooling
├── apps/
│   ├── web/            React + tRPC web app (simulated device data)
│   ├── mobile/         Single Health Hub specification (no source yet)
│   ├── web-app/        PWA prototypes
│   ├── desktop-app/    Python desktop prototypes
│   └── browser-extension/  HEALTH-KEY ULTRA browser extension
├── api/                OpenAPI spec, API docs page, JS/Python/Swift SDKs
├── verification/       L1 static checks and algorithm tests
├── simulation/         Python circuit, power, signal-integrity and sensor models
├── prototype/          Bring-up, calibration and L3 test tooling
├── clinical/           IRB protocol draft, consent form, analysis scripts
├── regulatory/         Regulatory planning documents (drafts)
├── patent/             Patent filings and figures
├── academic/           Paper and white-paper drafts, citations
├── docs/               Developer docs, wiki snapshot, images
├── roadmap/, branding/, legal/, eb1a/
└── .ai/, AGENTS.md, CLAUDE.md, QUALITY.md, TESTING.md, VERIFY.md   Contributor and agent rules
```

---

## Documentation

| Topic | Location |
|---|---|
| Documentation index | [docs/README.md](docs/README.md) |
| Architecture documents (organisation standard set) | [docs/architecture/README.md](docs/architecture/README.md) |
| Wiki snapshot | [docs/wiki/Home.md](docs/wiki/Home.md), [Getting started](docs/wiki/Getting-Started.md) |
| Zephyr development setup | [docs/CONTRIBUTING-zephyr.md](docs/CONTRIBUTING-zephyr.md) |
| Device READMEs | [HEALTH-KEY ULTRA](devices/health-key-ultra/README.md), [HEALTH-BAND Neuro](devices/health-band-neuro/README.md), [HEALTH-RING](devices/health-ring/README.md), [HEALTH-LAB](devices/health-lab/README.md) |
| Mobile app specification | [apps/mobile/README.md](apps/mobile/README.md), [HEALTH_HUB_ARCHITECTURE.md](apps/mobile/HEALTH_HUB_ARCHITECTURE.md), [PAIRING_FLOW_SPECIFICATION.md](apps/mobile/PAIRING_FLOW_SPECIFICATION.md) |
| API | [api/openapi/eos-health-api.yaml](api/openapi/eos-health-api.yaml) |
| Verification and simulation reports | [VERIFICATION_REPORT.md](VERIFICATION_REPORT.md), [L2_SIMULATION_REPORT.md](L2_SIMULATION_REPORT.md), [L3_VERIFICATION_REPORT.md](L3_VERIFICATION_REPORT.md) |
| Reliability test specifications | [docs/RELIABILITY_SPECIFICATIONS.md](docs/RELIABILITY_SPECIFICATIONS.md) |
| Regulatory planning | [regulatory/master/MASTER_REGULATORY_SUBMISSION_CHECKLIST.md](regulatory/master/MASTER_REGULATORY_SUBMISSION_CHECKLIST.md) |
| Roadmaps | [roadmap/README.md](roadmap/README.md), [PRODUCT_MATURITY_ROADMAP.md](PRODUCT_MATURITY_ROADMAP.md), [TODO.md](TODO.md) |

---

## Patent portfolio

| Device | Application / docket | Filed | Non-provisional deadline |
|---|---|---|---|
| HEALTH-KEY ULTRA | U.S. App. No. 64/073,334 (provisional) | May 23, 2026 | May 23, 2027 |
| HEALTH-BAND Neuro | U.S. App. No. 64/076,078 (provisional) | May 27, 2026 | May 27, 2027 |
| HEALTH-RING | Docket EOS-2026-003 | Provisional drafted; not yet filed per [PATENT_STATUS.md](devices/health-ring/PATENT_STATUS.md) | — |
| HEALTH-LAB | Docket EOS-2026-004 | Provisional drafted; not yet filed per [PATENT_STATUS.md](devices/health-lab/PATENT_STATUS.md) | — |

Inventor: Srikanth Patchava, with affiliation to the EmbeddedOS (EoS) Research Foundation. Filing details: [devices/health-key-ultra/PATENT_STATUS.md](devices/health-key-ultra/PATENT_STATUS.md), [devices/health-band-neuro/PATENT_STATUS.md](devices/health-band-neuro/PATENT_STATUS.md), and [patent/](patent/).

---

## Organisation design

- Package: https://github.com/embeddedos-org/.github/tree/master/docs/ecosystem (the adoption edition is on branch `docs/ecosystem-v10-2-1`)
- Architecture documents: [docs/architecture/README.md](docs/architecture/README.md)
- Adoption issue: [eos-health#106](https://github.com/embeddedos-org/eos-health/issues/106)
- Backlog issues: [EI16 (claims and evidence cleanup)](https://github.com/embeddedos-org/.github/issues/57), [EI18 (evidence store and CI hygiene)](https://github.com/embeddedos-org/.github/issues/58)

---

## Related repositories

| Repository | Purpose |
|---|---|
| [ePhysicalAI-PCB-Hardware-Designs](https://github.com/embeddedos-org/ePhysicalAI-PCB-Hardware-Designs) | Earlier CAD designs; HEALTH-RING and HEALTH-LAB in this repo supersede them |
| [embeddedos-org.github.io](https://github.com/embeddedos-org/embeddedos-org.github.io) | EoS website |

---

## Contributing

Read [AGENTS.md](AGENTS.md) and [CLAUDE.md](CLAUDE.md) for the repository rules, and [TESTING.md](TESTING.md) and [VERIFY.md](VERIFY.md) before claiming a change works. Pull requests use [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md) and must close an issue in this repository with a keyword such as `Fixes #123`. Security-sensitive changes follow [SECURITY-STANDARDS.md](SECURITY-STANDARDS.md).

Do not commit patient or participant data, credentials, signing keys, build output or downloaded SDKs.

---

## License

MIT License, Copyright (c) 2024-2026 EmbeddedOS (EoS) Research Foundation. See [LICENSE](LICENSE).

Some design documents mention CERN-OHL-S v2 for hardware; no separate hardware license file is included, so [LICENSE](LICENSE) is the license that applies to this repository.

---

## Author

**Srikanth Patchava**
Founder, EmbeddedOS (EoS) Research Foundation
srikanth.patchava@outlook.com
[embeddedos-org.github.io](https://embeddedos-org.github.io) · [Academia.edu](https://independent.academia.edu/SrikanthPatchava)
