# eos-health: System overview

- Status: Proposed
- Last verified against: main at c258468
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

## Purpose and scope

eos-health is a design, firmware and documentation mono-repository for four wearable health-monitoring device concepts and their companion software ([`README.md`](../../README.md)):

| Device | Repository folder | Hardware files present |
| --- | --- | --- |
| HEALTH-KEY ULTRA (USB-C key) | [`devices/health-key-ultra/`](../../devices/health-key-ultra) | Design notes; schematic, PCB and BOM folders hold placeholders |
| HEALTH-BAND Neuro (wristband) | [`devices/health-band-neuro/`](../../devices/health-band-neuro) | Design notes; schematic, PCB and BOM folders hold placeholders |
| HEALTH-RING (finger ring, base and Ultra tiers) | [`devices/health-ring/`](../../devices/health-ring) | KiCad schematic [`devices/health-ring/hardware/pcb/health-ring.kicad_sch`](../../devices/health-ring/hardware/pcb/health-ring.kicad_sch) |
| HEALTH-LAB (biosensor patch, base and Ultra tiers) | [`devices/health-lab/`](../../devices/health-lab) | KiCad schematic [`devices/health-lab/hardware/pcb/health-lab.kicad_sch`](../../devices/health-lab/hardware/pcb/health-lab.kicad_sch) |

In scope today:

- shared firmware modules (BLE, OTA, power, crash recovery, data buffer, provisioning, health algorithms) in [`firmware/shared/`](../../firmware/shared) and per-device Zephyr application sketches in `firmware/<device>/src/main/main.c`;
- host-testable signal processing for HEALTH-BAND Neuro in [`devices/health-band-neuro/firmware/`](../../devices/health-band-neuro/firmware) and [`firmware/health-band-neuro/`](../../firmware/health-band-neuro);
- a web app ([`apps/web/`](../../apps/web)) whose device data comes from a server-side WebSocket simulator ([`apps/web/server/simulation.ts`](../../apps/web/server/simulation.ts));
- an OpenAPI definition ([`api/openapi/eos-health-api.yaml`](../../api/openapi/eos-health-api.yaml)) and JavaScript, Python and Swift client SDKs ([`api/sdks/`](../../api/sdks));
- Python design aids: L1 checks ([`verification/`](../../verification)), simulations ([`simulation/`](../../simulation)), prototype bring-up and L3 runner ([`prototype/`](../../prototype)) and clinical analysis with a synthetic demo mode ([`clinical/analysis/`](../../clinical/analysis));
- planning documents for regulatory, clinical, patent and academic work ([`regulatory/`](../../regulatory), [`clinical/`](../../clinical), [`patent/`](../../patent), [`academic/`](../../academic)).

The organisation design scopes the repository as "scoped health-domain research with independently approved evidence" at L10 (`architecture.md` §1.2 and §2). In the [component catalog](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/baseline/component-catalog.md) it is the implementation home of the "Domain packages" cluster (specific intended use to scoped product, with independent safety, regulatory, evaluation and support gates), and it owns capability register entry V1029 (clinical and domain separation, gates G9 and HC0 to HC4). The [end-to-end flow](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/end-to-end-flow.md) records that domain packages appear in no flow stage, contract or release scope (finding 29, EI31). The traceability of every design flow to this repository is in [README.md](README.md#design-flow-traceability).

One device function is a physical output: HEALTH-BAND Neuro drives a transcutaneous electrical nerve stimulation (TENS) stage ([`firmware/health-band-neuro/algorithms/tens_controller.c`](../../firmware/health-band-neuro/algorithms/tens_controller.c)). This places the band under the design's local control authority rules (ADR-207) in addition to the health-domain rules.

## Out of scope

- **Clinical suitability.** The design states that eos-health does not own "clinical suitability inherited from the OS" (`architecture.md` §2). The repository README states that nothing in it is a medical device and that none of it has been built as hardware, clinically tested, cleared or certified ([`README.md`](../../README.md), section "Status").
- **Hardware home.** Physical board facts, ECAD, V0 to V4 validation and BOM belong to ePhysicalAI-PCB-Hardware-Designs (ADR-206). The repository currently keeps its own schematics; see [Gaps](#gaps).
- **Boot, image format and field update.** These belong to eBoot and eFirmware (EC09, EC16, ADR-205). The repository currently has its own OTA module and release script; see [Gaps](#gaps).
- **Composition into a stack.** embeddedos-stack is the one composer (ADR-203); eos-health does not compose profiles.
- **The core OS health service.** The README separates this repository from `eos-healthd`, the system health-monitoring service in the core OS ([`README.md`](../../README.md), section "Where it fits in EoS").
- **Mobile app code.** [`apps/mobile/`](../../apps/mobile) holds specifications only; `apps/mobile/src`, `apps/mobile/android` and `apps/mobile/ios` contain only `.gitkeep`.

## Context diagram

Current state. Solid arrows exist in the repository; dashed arrows are planned or target relationships.

```mermaid
flowchart TB
  subgraph EH["eos-health"]
    DEVF["devices/ (4 device folders)"]
    SHFW["firmware/shared (C modules)"]
    SKETCH["firmware/health-* sketches"]
    WEB["apps/web (React, tRPC, Express)"]
    SIM["apps/web/server/simulation.ts"]
    API["api/openapi + api/sdks"]
    PY["verification/, simulation/, prototype/, clinical/analysis"]
    CI[".github/workflows/firmware-test.yml"]
  end
  ZEPHYR["Zephyr RTOS (external)"]
  NRF5["nRF5 SDK 17.1.0 (external, NRF5_SDK_PATH)"]
  MANUS["Manus OAuth and forge services (external)"]
  MYSQL["MySQL database (external, DATABASE_URL)"]
  ORGGH["embeddedos-org/.github linked-issue policy"]
  PCB["ePhysicalAI-PCB-Hardware-Designs"]
  EFW["eFirmware and eBoot"]
  MOB["Single Health Hub mobile app (spec only)"]
  SKETCH --> SHFW
  SKETCH --> ZEPHYR
  SHFW --> NRF5
  SIM --> WEB
  WEB --> MANUS
  WEB --> MYSQL
  CI --> SHFW
  CI --> DEVF
  CI --> ORGGH
  PY --> SHFW
  DEVF -. "target: register boards (ADR-206)" .-> PCB
  SHFW -. "target: OTA and image format (EC09, EC16)" .-> EFW
  DEVF -. "planned BLE link" .-> MOB
  MOB -. "planned TENS command" .-> SKETCH
  MOB -. "planned" .-> WEB
```

## Deployment or build targets

| Target | Defined in | What builds today |
| --- | --- | --- |
| Host unit tests (gcc, CMake, Unity) | [`devices/health-band-neuro/firmware/CMakeLists.txt`](../../devices/health-band-neuro/firmware/CMakeLists.txt), [`firmware/health-band-neuro/tests/CMakeLists.txt`](../../firmware/health-band-neuro/tests/CMakeLists.txt), [`firmware/shared/tests/CMakeLists.txt`](../../firmware/shared/tests/CMakeLists.txt) | Built and run in CI with pinned expected counts 4, 2 and 1 ([`.github/workflows/firmware-test.yml`](../../.github/workflows/firmware-test.yml)). The CI run for c258468 on 2026-12-14 concluded "success" (GitHub Actions run list) |
| HEALTH-BAND Neuro nRF52840 ELF | [`devices/health-band-neuro/firmware/CMakeLists.txt`](../../devices/health-band-neuro/firmware/CMakeLists.txt) (`EOS_BUILD_FIRMWARE_ELF`) | Does not configure: 18 sources and the linker script are not in the repository. CI job `firmware-elf-gap` asserts that the configure step keeps failing with the missing files named |
| nRF5 SDK firmware for all four devices | [`firmware/build-system/CMakeLists.txt`](../../firmware/build-system/CMakeLists.txt) (`EOS_DEVICE`, `NRF5_SDK_PATH`) | Not built in CI; no target build is recorded in the repository |
| Zephyr ztest suites | [`firmware/shared/data-buffer/tests/`](../../firmware/shared/data-buffer/tests), [`firmware/shared/provisioning/tests/`](../../firmware/shared/provisioning/tests) | Need `ZEPHYR_BASE` ([`docs/CONTRIBUTING-zephyr.md`](../CONTRIBUTING-zephyr.md)); not run in CI |
| Web app (Node.js server and Vite client) | [`apps/web/package.json`](../../apps/web/package.json) scripts `dev`, `build`, `start`, `test`, `check` | Not built or tested in CI; not verified |
| PWA prototypes | [`apps/web-app/health-key-ultra/`](../../apps/web-app/health-key-ultra), [`apps/web-app/health-band-neuro/`](../../apps/web-app/health-band-neuro) | Static files; no build step |
| Desktop prototypes (Python packages) | [`apps/desktop-app/health-band-neuro/setup.py`](../../apps/desktop-app/health-band-neuro/setup.py), [`apps/desktop-app/health-key-ultra/setup.py`](../../apps/desktop-app/health-key-ultra/setup.py) | Not built in CI; not verified |
| Browser extension | [`apps/browser-extension/health-key-ultra/`](../../apps/browser-extension/health-key-ultra) | No build step; not verified |

## Current state

- **Maturity.** Audited Experimental; the README states "Experimental, pre-prototype" ([`README.md`](../../README.md)).
- **Hardware.** KiCad schematics exist for HEALTH-RING and HEALTH-LAB only; no prototype has been assembled ([`README.md`](../../README.md), "Status" table). The README "Related repositories" section states that the HEALTH-RING and HEALTH-LAB designs in this repository supersede earlier CAD designs in ePhysicalAI-PCB-Hardware-Designs.
- **Firmware.** Not buildable into a device image. The four `firmware/<device>/src/main/main.c` sketches include headers that are not in the repository (for example `firmware/health-ring/src/main/main.c` includes `../sensors/ring_sensors.h`, which does not exist). [`firmware/shared/sensor-drivers/`](../../firmware/shared/sensor-drivers), [`firmware/shared/tflite-runtime/`](../../firmware/shared/tflite-runtime) and [`firmware/shared/ebuild/`](../../firmware/shared/ebuild) contain only `.gitkeep`.
- **Verified by CI.** Seven host unit tests across three CMake trees, and the inverted ELF-gap check ([`.github/workflows/firmware-test.yml`](../../.github/workflows/firmware-test.yml)). No other test suite runs in CI.
- **Web app.** Built from a Manus web-app template ([`apps/web/README.md`](../../apps/web/README.md)); live data is simulated ([`apps/web/server/simulation.ts`](../../apps/web/server/simulation.ts)).
- **Organisation integration.** The repository consumes no organisation repository at build or run time. Its only organisation dependency is the reusable linked-issue policy workflow ([`.github/workflows/linked-issue.yml`](../../.github/workflows/linked-issue.yml)).
- **Subsystems.** 40 subsystems (source trees, apps, tools and document collections); each has a subsection in [COMPONENT-DESIGN.md](COMPONENT-DESIGN.md#subsystem-detail) and a row in the [coverage table](README.md#subsystem-coverage).

## Target state (v10.2.1)

- **Role.** L10 domain package, research, with "independently approved evidence" (`architecture.md` §2). Research work may stay Experimental; it cannot enter a profile without meeting the gate floor (`architecture.md` §11, G9 "separate domain governance").
- **Claims.** Every public status statement uses the org maturity scale and links evidence; false compliance and safety documents (EH-01, EH-03) are corrected or removed; "Production Ready" and "Production Release" labels are retitled (EI16, ADR-208).
- **Hardware.** Board facts and ECAD are registered in ePhysicalAI-PCB-Hardware-Designs, and any board descriptor in this repository is derived from it and carries its board ID (ADR-206 decision 1; contracts EC03, EC04).
- **Update path.** OTA and programming go through eFirmware and eBoot (adoption map; EC09, EC16; ADR-205 field installation authority).
- **Evidence.** Tests produce typed results per exact target, operation and artifact; simulation never counts as hardware evidence (ADR-208, EC06). Evidence retention and quota follow EI18.
- **Intended use.** Each device and function states its health intended-use gate (HC0 bench or simulation to HC4 intervention) and inherits no certification (register V1029; glossary HC0-HC4); domain expansion is a G9 step (roadmap task T24).
- **Integration path.** How the firmware relates to the eos L2 to L5 owners, which release scope applies and which envelopes devices use is decided under EI31 ([eos-health#114](https://github.com/embeddedos-org/eos-health/issues/114)); zone placement under EI30.
- **CI.** Lanes live only in the allowlisted workflow files (`ci.yml`, `pr-policy.yml`, `codeql.yml`, `scorecard.yml`, `scheduled.yml`, `release.yml`, `docs.yml`), with pull-request CI behind the approval gate (EI18; [eos-health#101](https://github.com/embeddedos-org/eos-health/issues/101)).

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| Documents carry "Production Ready" or "Production Release" status without evidence | [`SIMULATION_AND_COMPLIANCE_REPORT.md`](../../SIMULATION_AND_COMPLIANCE_REPORT.md) line 2; `docs/datasheets/*_Datasheet_v1.0.md` line 4 (four files); [`api/docs/index.html`](../../api/docs/index.html) line 300; [`verification/test_corner_cases.py`](../../verification/test_corner_cases.py) line 759 prints "PRODUCTION READY" | EI16 ([.github#57](https://github.com/embeddedos-org/.github/issues/57)); datasheet figures also [#98](https://github.com/embeddedos-org/eos-health/issues/98), [#97](https://github.com/embeddedos-org/eos-health/issues/97) |
| The maturity roadmap marks "EoS Firmware" and "Health Algorithms" as "Complete" for all four devices and regulatory documentation as complete, while the firmware is not buildable | [`PRODUCT_MATURITY_ROADMAP.md`](../../PRODUCT_MATURITY_ROADMAP.md) pillar tables; [`README.md`](../../README.md) "Status"; `firmware-elf-gap` job in [`.github/workflows/firmware-test.yml`](../../.github/workflows/firmware-test.yml) | EI16 ([.github#57](https://github.com/embeddedos-org/.github/issues/57)) |
| Regulatory and compliance planning documents have not been checked against the EI16 claim-evidence rule (audit IDs EH-01, EH-03) | [`docs/HIPAA_AND_FDA_COMPLIANCE.md`](../HIPAA_AND_FDA_COMPLIANCE.md); [`regulatory/`](../../regulatory); [`clinical/regulatory/`](../../clinical/regulatory) | EI16 ([.github#57](https://github.com/embeddedos-org/.github/issues/57)) |
| Hardware design files live in this repository and the README says they supersede the hardware repository, which contradicts ADR-206 (one hardware home) | [`devices/health-ring/hardware/pcb/health-ring.kicad_sch`](../../devices/health-ring/hardware/pcb/health-ring.kicad_sch); [`devices/health-lab/hardware/pcb/health-lab.kicad_sch`](../../devices/health-lab/hardware/pcb/health-lab.kicad_sch); [`README.md`](../../README.md) "Related repositories" | [eos-health#106](https://github.com/embeddedos-org/eos-health/issues/106) |
| The design places eos-health at L10 on the EoS runtime layers, but the firmware targets Zephyr and the nRF5 SDK directly and uses no organisation L2 to L5 component; the design is silent on how a domain package on a third-party RTOS consumes eos, eBoot, eFirmware or eSec | [`firmware/build-system/CMakeLists.txt`](../../firmware/build-system/CMakeLists.txt) (nRF5 SDK); `firmware/health-ring/src/main/main.c` (Zephyr includes); `architecture.md` §1.2 and §1.3 | [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117) |
| docs/README.md links device folders that do not exist and describes directories that hold only placeholders | [`docs/README.md`](../README.md) links `devices/smart-ring-pro/` and `devices/smart-patch-pro/` (absent) and lists `docs/api/`, `docs/developer-guide/`, `docs/user-guide/` (each holds only `.gitkeep`) | [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117) |
