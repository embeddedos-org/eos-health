# eos-health: Architecture document set

- Status: Proposed
- Last verified against: main at c258468
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

This directory is the architecture document set for eos-health, written to the organisation [architecture template](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/architecture-template.md). The [adoption map](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/adoption-map.md) assigns eos-health the **standard set**: all eight files, each with every required heading, written from the repository's own code and scaled to its size. Before this set, the directory held only `.gitkeep`, which is kept.

## Role in the ecosystem

eos-health is a **health domain package on runtime layer L10, research** (adoption map row "Health domain package (L10), research"). The organisation architecture (`architecture.md`, §1.2 stable runtime layers and §2 repository ownership table) records this target responsibility:

| Field | Value (target, from `architecture.md`) |
| --- | --- |
| Authoritative responsibility | Scoped health-domain research with independently approved evidence |
| Explicitly not owned | Clinical suitability inherited from the OS |
| Current state recorded by the design | Only `docs/architecture/.gitkeep`; no device firmware image; false compliance and readiness claims (EH-01, EH-03). Hardware to be registered in ePhysicalAI-PCB-Hardware-Designs; OTA via eFirmware, eBoot and eSec |
| Catalog cluster | "Domain packages" (eos-health, eos-aero, later domains): specific intended use to scoped product; independent safety, regulatory, evaluation and support gates |
| Register entry owned | V1029 Clinical and domain separation (gates G9 and HC0 to HC4) |
| Backlog item owned as primary | EI31 Domain-package (L10) integration path ([eos-health#114](https://github.com/embeddedos-org/eos-health/issues/114)) |

The [end-to-end flow](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/end-to-end-flow.md) does not name eos-health in any stage table; its finding 29 records that "eos-health and eos-aero appear in no flow stage, contract or release scope, and their firmware does not use eos components" (fix: EI31). The stages still apply to the device work the repository describes; the mapping is in [EXECUTION-FLOW.md](EXECUTION-FLOW.md#place-in-the-end-to-end-flow).

What the repository holds today (details in [SYSTEM-OVERVIEW.md](SYSTEM-OVERVIEW.md) and [COMPONENT-DESIGN.md](COMPONENT-DESIGN.md#subsystem-detail)):

- design notes, patent material and KiCad schematics for four wearable devices under [`devices/`](../../devices);
- shared firmware modules and Zephyr application sketches under [`firmware/`](../../firmware), including a TENS stimulation controller, with host unit tests for the HEALTH-BAND Neuro signal-processing code;
- a React and tRPC web app driven by a server-side device simulator in [`apps/web/`](../../apps/web), and app prototypes and a mobile-app specification under [`apps/`](../../apps);
- an OpenAPI definition and client SDKs in [`api/`](../../api);
- Python verification, simulation, prototype bring-up, calibration and clinical-analysis scripts in [`verification/`](../../verification), [`simulation/`](../../simulation), [`prototype/`](../../prototype) and [`clinical/analysis/`](../../clinical/analysis);
- regulatory, clinical, patent, academic and branding documents.

```mermaid
flowchart LR
  subgraph EH["eos-health (L10 domain package, research)"]
    DEV["devices/ design notes and KiCad"]
    FW["firmware/ shared modules, sketches, TENS"]
    WEB["apps/web (simulated device data)"]
    API["api/ OpenAPI and SDKs"]
    TOOLS["verification/, simulation/, prototype/"]
  end
  PCB["ePhysicalAI-PCB-Hardware-Designs (hardware home, ADR-206)"]
  FWU["eFirmware and eBoot (EC09, EC16)"]
  EOS["eos L2 to L5 (EI31)"]
  DEV -. "target: register boards" .-> PCB
  FW -. "target: OTA and image format" .-> FWU
  FW -. "target: integration path" .-> EOS
  FW --> TOOLS
  WEB --> API
```

## Audited maturity

**Experimental** (Phase 1 audit, 2026-12-15, as printed in the adoption map). The audit IDs printed for eos-health in the adoption map are EH-01 and EH-03. The repository README also labels itself "Experimental, pre-prototype" ([`README.md`](../../README.md), section "Status"). Other documents in the repository carry stronger status labels; they are listed as claims gaps in [SYSTEM-OVERVIEW.md](SYSTEM-OVERVIEW.md#gaps).

## Document index

| File | Content |
| --- | --- |
| [SYSTEM-OVERVIEW.md](SYSTEM-OVERVIEW.md) | Purpose, scope, context, build and deployment targets |
| [COMPONENT-DESIGN.md](COMPONENT-DESIGN.md) | Component table, one subsection per subsystem, public interfaces, extension points |
| [DATA-FLOW.md](DATA-FLOW.md) | Device, engineering and web formats, flow-matrix participation, persistence, evidence |
| [DEPENDENCY-GRAPH.md](DEPENDENCY-GRAPH.md) | Toolchains, SDKs, packages, pins, vendored code, version sources, organisation repositories, licences |
| [EXECUTION-FLOW.md](EXECUTION-FLOW.md) | Entry points, firmware, TENS, bring-up and web sequences, CI jobs, diagrams 05, 07 and 08, end-to-end stages |
| [ERROR-HANDLING.md](ERROR-HANDLING.md) | Error codes per layer, timeouts, pass, fail and not-run semantics, recovery |
| [SECURITY-ARCHITECTURE.md](SECURITY-ARCHITECTURE.md) | Assets, zones, controls present and required, forbidden flows F28 to F34 |

### Subsystem coverage

Every top-level subsystem at c258468, one level deeper where a directory holds independent parts (`devices/`, `firmware/shared/`, `apps/`). "Code" means source that builds or runs on a host; "documents" means no executable content; "placeholder" means `.gitkeep` only. Vendored components are listed in [DEPENDENCY-GRAPH.md](DEPENDENCY-GRAPH.md#vendored-and-copied-components).

| # | Subsystem | Path | Where described | Status |
| --- | --- | --- | --- | --- |
| 1 | HEALTH-BAND Neuro design folder | `devices/health-band-neuro/` | [COMPONENT-DESIGN.md §1](COMPONENT-DESIGN.md#1-health-band-neuro-design-folder) | Documents; described |
| 2 | HEALTH-KEY ULTRA design folder | `devices/health-key-ultra/` | [COMPONENT-DESIGN.md §2](COMPONENT-DESIGN.md#2-health-key-ultra-design-folder) | Documents and placeholders; described |
| 3 | HEALTH-RING design folder | `devices/health-ring/` | [COMPONENT-DESIGN.md §3](COMPONENT-DESIGN.md#3-health-ring-design-folder) | KiCad schematic; described |
| 4 | HEALTH-LAB design folder | `devices/health-lab/` | [COMPONENT-DESIGN.md §4](COMPONENT-DESIGN.md#4-health-lab-design-folder) | KiCad schematic; described |
| 5 | HEALTH-BAND Neuro DSP library | `devices/health-band-neuro/firmware/` | [COMPONENT-DESIGN.md §5](COMPONENT-DESIGN.md#5-health-band-neuro-dsp-library) | Code; 4 tests in CI; described |
| 6 | BLE manager | `firmware/shared/ble-stack/` | [COMPONENT-DESIGN.md §6](COMPONENT-DESIGN.md#6-ble-manager) | Code, not buildable; described |
| 7 | OTA manager | `firmware/shared/ota/` | [COMPONENT-DESIGN.md §7](COMPONENT-DESIGN.md#7-ota-manager) | Code, not buildable; described |
| 8 | Power manager | `firmware/shared/power/` | [COMPONENT-DESIGN.md §8](COMPONENT-DESIGN.md#8-power-manager) | Code, not buildable; described |
| 9 | Crash recovery | `firmware/shared/crash-recovery/` | [COMPONENT-DESIGN.md §9](COMPONENT-DESIGN.md#9-crash-recovery) | Code, not buildable; described |
| 10 | Data buffer | `firmware/shared/data-buffer/` | [COMPONENT-DESIGN.md §10](COMPONENT-DESIGN.md#10-data-buffer) | Code; ztest suite not in CI; described |
| 11 | Provisioning | `firmware/shared/provisioning/` | [COMPONENT-DESIGN.md §11](COMPONENT-DESIGN.md#11-provisioning) | Code; ztest suite not in CI; described |
| 12 | Health algorithms | `firmware/shared/health-algorithms/` | [COMPONENT-DESIGN.md §12](COMPONENT-DESIGN.md#12-health-algorithms) | Code, not buildable; described |
| 13 | Factory test station | `firmware/shared/factory-test/` | [COMPONENT-DESIGN.md §13](COMPONENT-DESIGN.md#13-factory-test-station) | Code (demo mode); described |
| 14 | Shared constants guard | `firmware/shared/tests/` | [COMPONENT-DESIGN.md §14](COMPONENT-DESIGN.md#14-shared-constants-guard) | Code; 1 test in CI; described |
| 15 | Shared firmware placeholders | `firmware/shared/{sensor-drivers,tflite-runtime,ebuild}/` | [COMPONENT-DESIGN.md §15](COMPONENT-DESIGN.md#15-shared-firmware-placeholders) | Placeholder; described |
| 16 | HEALTH-BAND Neuro firmware tree | `firmware/health-band-neuro/` | [COMPONENT-DESIGN.md §16](COMPONENT-DESIGN.md#16-health-band-neuro-firmware-tree) | Code; 2 tests in CI; described with diagram |
| 17 | Device sketches | `firmware/health-{key-ultra,ring,lab}/` | [COMPONENT-DESIGN.md §17](COMPONENT-DESIGN.md#17-device-sketches) | Code, not buildable; described |
| 18 | Legacy device placeholders | `firmware/smart-{patch,ring}-pro/` | [COMPONENT-DESIGN.md §18](COMPONENT-DESIGN.md#18-legacy-device-placeholders) | Placeholder; described |
| 19 | Firmware build and release tooling | `firmware/build-system/` | [COMPONENT-DESIGN.md §19](COMPONENT-DESIGN.md#19-firmware-build-and-release-tooling) | Code; tests not in CI; described |
| 20 | Web app | `apps/web/` | [COMPONENT-DESIGN.md §20](COMPONENT-DESIGN.md#20-web-app) | Code; tests not in CI; described with diagram |
| 21 | PWA prototypes | `apps/web-app/` | [COMPONENT-DESIGN.md §21](COMPONENT-DESIGN.md#21-pwa-prototypes) | Code (static); described |
| 22 | Desktop prototypes | `apps/desktop-app/`, `apps/desktop/` | [COMPONENT-DESIGN.md §22](COMPONENT-DESIGN.md#22-desktop-prototypes) | Code; tests not in CI; described |
| 23 | Browser extension | `apps/browser-extension/` | [COMPONENT-DESIGN.md §23](COMPONENT-DESIGN.md#23-browser-extension) | Code (static); described |
| 24 | Mobile hub specification | `apps/mobile/`, `apps/mobile-app/` | [COMPONENT-DESIGN.md §24](COMPONENT-DESIGN.md#24-mobile-hub-specification) | Documents; described |
| 25 | API definition and SDKs | `api/` | [COMPONENT-DESIGN.md §25](COMPONENT-DESIGN.md#25-api-definition-and-sdks) | Code; tests not in CI; described |
| 26 | L1 verification | `verification/` | [COMPONENT-DESIGN.md §26](COMPONENT-DESIGN.md#26-l1-verification) | Code; tests not in CI; described |
| 27 | L2 simulations | `simulation/` | [COMPONENT-DESIGN.md §27](COMPONENT-DESIGN.md#27-l2-simulations) | Code; described |
| 28 | Prototype and L3 tooling | `prototype/` | [COMPONENT-DESIGN.md §28](COMPONENT-DESIGN.md#28-prototype-and-l3-tooling) | Code; tests not in CI; described with diagram |
| 29 | Clinical | `clinical/` | [COMPONENT-DESIGN.md §29](COMPONENT-DESIGN.md#29-clinical) | Code (demo data) and documents; described |
| 30 | Regulatory planning | `regulatory/` | [COMPONENT-DESIGN.md §30](COMPONENT-DESIGN.md#30-regulatory-planning) | Documents; described |
| 31 | Patent material | `patent/` | [COMPONENT-DESIGN.md §31 to §33](COMPONENT-DESIGN.md#31-to-33-patent-academic-and-personal-portfolio-material) | Documents; described; no design home |
| 32 | Academic material | `academic/` | [COMPONENT-DESIGN.md §31 to §33](COMPONENT-DESIGN.md#31-to-33-patent-academic-and-personal-portfolio-material) | Documents; described; no design home |
| 33 | Personal portfolio material | `eb1a/` | [COMPONENT-DESIGN.md §31 to §33](COMPONENT-DESIGN.md#31-to-33-patent-academic-and-personal-portfolio-material) | Documents; described; no design home |
| 34 | Documentation | `docs/` | [COMPONENT-DESIGN.md §34](COMPONENT-DESIGN.md#34-documentation) | Documents and media; described |
| 35 | Branding placeholders | `branding/` | [COMPONENT-DESIGN.md §35 to §37](COMPONENT-DESIGN.md#35-to-37-branding-legal-and-roadmap) | Placeholder; described |
| 36 | Legal | `legal/` | [COMPONENT-DESIGN.md §35 to §37](COMPONENT-DESIGN.md#35-to-37-branding-legal-and-roadmap) | Documents; described |
| 37 | Roadmap | `roadmap/` | [COMPONENT-DESIGN.md §35 to §37](COMPONENT-DESIGN.md#35-to-37-branding-legal-and-roadmap) | Documents; described |
| 38 | CI and repository policy | `.github/` | [COMPONENT-DESIGN.md §38](COMPONENT-DESIGN.md#38-ci-and-repository-policy), [EXECUTION-FLOW.md](EXECUTION-FLOW.md#build-test-and-release-flow-through-the-allowlisted-workflows) | Configuration; described |
| 39 | Agent and process standards | `.ai/` and root standards | [COMPONENT-DESIGN.md §39](COMPONENT-DESIGN.md#39-agent-and-process-standards) | Documents; described |
| 40 | Root reports and status documents | Root `*_REPORT.md`, `PRODUCT_MATURITY_ROADMAP.md`, `TODO.md` | [COMPONENT-DESIGN.md §40](COMPONENT-DESIGN.md#40-root-reports-and-status-documents), [DATA-FLOW.md](DATA-FLOW.md#provenance-and-evidence-records-produced) | Documents; described |

## Design-flow traceability

How each flow of the organisation design reaches this repository. "Implemented" needs code at c258468 that carries the responsibility; "partial" means some of it is in code or documents but not run, not tested or not in the designed shape; "not implemented" means nothing in the repository carries it; "not applicable" gives the reason. A bare "V1029" is a capability-register entry; "flow Fnn" is a [flow-matrix](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/baseline/flow-matrix.csv) row. Seeds from a keyword match on the design files were checked one by one: register E04 (eHealth, "eos watchdog and health service") and HW14 ("eos/health", media health) match the word "health" but belong to the eos core health service, which the README separates from this repository ([`README.md`](../../README.md), "Where it fits in EoS"), so they are listed as not applicable.

```mermaid
flowchart LR
  subgraph DESIGN["Organisation design v10.2.1"]
    CAT["Catalog: Domain packages (home); Firmware/OTA, Board, Protection/control, Model management, Trust (other homes)"]
    REG["Register: V1029 owned; V1021, V1033, H09, H07, S2-56 shared with domain owners"]
    FLW["Flow matrix: flow F01 to F05, F09, F10, F17 to F25, F27; deny F28 to F34"]
    DIA["Diagrams: 06 device D; 05 FW; 07 TRIAL; 08 E0"]
  end
  subgraph REPO["eos-health at c258468"]
    DOM["README intended-use statement, regulatory and clinical plans"]
    TENS["TENS controller"]
    OTA["Local OTA over MCUboot"]
    KICAD["KiCad schematics"]
    FUS["sensor_fusion.c"]
    WEBA["apps/web identity and data"]
  end
  CAT -->|"partial"| DOM
  CAT -.->|"local copy, conflicts with home"| OTA
  CAT -.->|"local copy, ADR-206"| KICAD
  REG -->|"partial"| DOM
  REG -->|"partial"| TENS
  REG -->|"partial"| FUS
  FLW -->|"partial"| TENS
  FLW -.->|"not implemented"| WEBA
  DIA -.->|"not placed (EI31)"| REPO
```

| Kind | Item | eos-health role in the design | Status | Evidence or reason |
| --- | --- | --- | --- | --- |
| Catalog cluster | Domain packages | Implementation home (with eos-aero): specific intended use to scoped product; independent safety, regulatory, evaluation and support gates | partial | Scope statement "not a medical device" in [`README.md`](../../README.md) "Status"; planning documents in [`regulatory/`](../../regulatory) and [`clinical/`](../../clinical); no gate evidence; no HC0 to HC4 label (gap in [DATA-FLOW.md](DATA-FLOW.md#gaps)); EI16, EI31 |
| Catalog cluster | Firmware/OTA/flashing | Not home (eFirmware, eBoot); the repository holds a local OTA manager, release packager and flashing scripts | not implemented as designed (local copy) | [`firmware/shared/ota/`](../../firmware/shared/ota), [`firmware/build-system/eos_release.py`](../../firmware/build-system/eos_release.py), [`prototype/bring-up/jlink/flash_all_devices.sh`](../../prototype/bring-up/jlink/flash_all_devices.sh); [eos-health#106](https://github.com/embeddedos-org/eos-health/issues/106) |
| Catalog cluster | Board, memory, storage | Not home (ePhysicalAI-PCB-Hardware-Designs) | not implemented as designed (local copy) | KiCad schematics in `devices/health-ring/hardware/pcb/` and `devices/health-lab/hardware/pcb/`; ADR-206; [eos-health#106](https://github.com/embeddedos-org/eos-health/issues/106) |
| Catalog cluster | Protection/control | Not named; the band's TENS output falls under it (home: eos and independent hardware) | partial | Local limits in [`firmware/health-band-neuro/algorithms/tens_controller.c`](../../firmware/health-band-neuro/algorithms/tens_controller.c); no independent protection design, no fault test; authority path gap in [SECURITY-ARCHITECTURE.md](SECURITY-ARCHITECTURE.md#gaps) |
| Catalog cluster | Fusion/world model | Not named (eos control, eAI); domain-level fusion exists | partial | [`firmware/shared/health-algorithms/sensor-fusion/sensor_fusion.c`](../../firmware/shared/health-algorithms/sensor-fusion/sensor_fusion.c) rule-based estimates; not built |
| Catalog cluster | Model management | Not named (eAI, eFirmware) | not implemented | `tflite_run_inference` declared, runtime absent; gap in [COMPONENT-DESIGN.md](COMPONENT-DESIGN.md#gaps) |
| Catalog cluster | Drivers; BSP/HAL; OS/runtime | Not named (eos, upstream) | not applicable today | Firmware uses Zephyr and the nRF5 SDK directly; `firmware/shared/sensor-drivers/` is a placeholder; relation to eos is EI31 |
| Catalog cluster | eNet/link/time/discovery | Not named (eos/net, eNet) | not applicable today | BLE peripheral in [`firmware/shared/ble-stack/`](../../firmware/shared/ble-stack); no IP or MQTT link; EI31 |
| Catalog cluster | Events and state; Observability | Not named (eos-eventd, eDB; eos, eObserve, eSec) | partial (device-local only) | Data buffer and crash log in device flash ([`firmware/shared/data-buffer/`](../../firmware/shared/data-buffer), [`firmware/shared/crash-recovery/`](../../firmware/shared/crash-recovery)) |
| Catalog cluster | Trust/key/identity/policy | Not named (eSec) | not implemented as designed (local identity) | Web app OAuth and `users` table; provisioning key record; gap in [SECURITY-ARCHITECTURE.md](SECURITY-ARCHITECTURE.md#gaps) |
| Catalog cluster | Operator UX; Fleet/cloud | Not named (gateway UI, eApps; eFleet deferred) | not implemented as designed (local web app) | [`apps/web/`](../../apps/web) with simulated data; zone placement EI30 |
| Catalog cluster | Build/SDK/CI | Not named (ebuild, .github, EoStudio); repository consumes `.github` | partial | CI host tests ([`.github/workflows/firmware-test.yml`](../../.github/workflows/firmware-test.yml)); `ebuild.config` read by no tool; [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117) |
| Catalog cluster | Simulation/HIL | Not named (EoSim, hardware repository) | not implemented as designed (local simulation) | [`simulation/`](../../simulation), [`prototype/test-runner/run_l3_verification.py`](../../prototype/test-runner/run_l3_verification.py); EI31 acceptance on EoSim descriptors; [eos-health#116](https://github.com/embeddedos-org/eos-health/issues/116) |
| Catalog cluster | Specifications/composer; Support/retirement | Not named | not applicable | No contract row names eos-health (EI29); no release exists to support |
| Catalog family | H industrial (domain adapters); L hardware | H maps to "selected domain adapters and controller" | not applicable | No industrial adapter; hardware family is the hardware repository's |
| Register | V1029 Clinical and domain separation | Owner (domain lead, eos-health, eos-aero); gates G9, HC0 to HC4 | partial | Intended use separated from the OS in [`README.md`](../../README.md) "Status" and "Where it fits in EoS"; no per-device HC level, approvals or evidence; patient data excluded by the "Contributing" rule; allocation to a backlog item is EI31 acceptance |
| Register | V1021 Independent protection and common-cause analysis | Co-owner (domain lead) | partial | TENS hazards listed in [`regulatory/risk-management/ISO14971_RISK_MANAGEMENT_FILE.md`](../../regulatory/risk-management/ISO14971_RISK_MANAGEMENT_FILE.md); not traced to code or tests (gap below) |
| Register | H09 eSafety and S2-59 | Co-owner (domain safety owner) | partial | Hazards and fallback in the risk file; local stop and ramp-down in `tens_controller.c`; G2 rig evidence needs hardware; gap below |
| Register | V1033 Standards applicability, licensing and data rights | Co-owner (domain) | partial | Standards mapped in [`regulatory/`](../../regulatory); "informed, mapped, tested, certified" not kept distinct (EI16); licence statements disagree (EI35) |
| Register | H07 eFusion | Co-owner ("eAI/domain adapter") | partial | [`firmware/shared/health-algorithms/sensor-fusion/sensor_fusion.c`](../../firmware/shared/health-algorithms/sensor-fusion/sensor_fusion.c) fuses ECG, SpO2, blood pressure and activity inputs on a 30-second update; `sensor_fusion.c` contains no timestamp or uncertainty handling, and its input type is declared in a header that is not in the repository; not built |
| Register | S2-56 eSensor | Co-owner ("domain adapter") | not implemented | Sensor drivers and board layer absent |
| Register | HW16, HW30, V1022 (flashing, board test and factory trace) | Not owner (eFirmware, hardware repository, EoSim, eSec) | not implemented as designed (local tooling) | [`prototype/hardware-l3/`](../../prototype/hardware-l3), [`firmware/shared/factory-test/`](../../firmware/shared/factory-test); gap in [COMPONENT-DESIGN.md](COMPONENT-DESIGN.md#gaps) |
| Register | V1015 Model bundle admission | Not owner (eAI) | not implemented | Inference hook only; gap in [COMPONENT-DESIGN.md](COMPONENT-DESIGN.md#gaps) |
| Register | V1023, V1032 (supply-chain evidence; public claims) | Not owner (ebuild, .github); eos-health is a subject | not implemented | Hand-written SBOM; claims under EI16 |
| Register | E04 eHealth; HW14 media health | Not owner (eos core health service) | not applicable | Keyword match only; `eos-healthd` is in the core OS ([`README.md`](../../README.md)) |
| Roadmap | T24 health domain adapter (G9); WP6/L10 healthcare adapters | Domain systems task | not implemented | G9 needs the earlier gates; no qualified profile |
| Flow | flow F01 | Produce (Z0 capture to control) | partial | Sensor and algorithm threads in `firmware/*/src/main/main.c`; sensor layer absent |
| Flow | flow F02 | Produce (Z0 control to output) | partial | `tens_controller.c` is the single caller of the output functions; not run |
| Flow | flow F03 | Produce (independent protection) | not implemented | No band board design in the repository |
| Flow | flow F04 | Carry (capture to inference) | not applicable today | Inference runtime absent |
| Flow | flow F05 | Produce (device publisher) | not implemented | BLE GATT to a phone; no broker or EC10 envelope |
| Flow | flow F09, flow F10 | Receive request, return result | partial (request) and not implemented (result) | Local TENS limits; no Z2 sender; band BLE service absent |
| Flow | flow F17 | Produce audit records | not implemented | Local crash and factory records only |
| Flow | flow F18 to flow F21 | Update path | partial | Local OTA over MCUboot test-and-confirm; target eFirmware ([eos-health#106](https://github.com/embeddedos-org/eos-health/issues/106)) |
| Flow | flow F19 | Artifact distribution | not implemented as designed | Web app `firmware_versions` catalogue; gap in [DATA-FLOW.md](DATA-FLOW.md#gaps) |
| Flow | flow F22, flow F23 | Cloud desired state and summaries | not implemented | No device data reaches the web app |
| Flow | flow F24, flow F25 | Release intake and publish | not implemented | No release lane; EI27 |
| Flow | flow F27 | Factory enrolment | not implemented as designed | Local provisioning record and GATT handler; EI10 is the org item |
| Flow | flow F28 to flow F34 | Deny | required; no negative test | [SECURITY-ARCHITECTURE.md](SECURITY-ARCHITECTURE.md#forbidden-flows-the-repository-must-deny) |
| Flow | flow F06 to F08, F11 to F16, F26 | None | not applicable | Gateway, agent, media and enterprise flows |
| Diagram | `diagrams/00-end-to-end-flow.mmd` | Not placed (finding 29) | not applicable today | Stage mapping in [EXECUTION-FLOW.md](EXECUTION-FLOW.md#place-in-the-end-to-end-flow); EI31 |
| Diagram | `diagrams/01-ecosystem.mmd`, `02-ownership-and-dependencies.mmd` | Not placed; nearest nodes SW ("Build: native SDKs, eos, firmware") and PORTAL | not applicable today | EI31 |
| Diagram | `diagrams/03-adoption-journeys.mmd` | Would enter as EXIST ("Import existing native project") | not implemented | No ebuild import |
| Diagram | `diagrams/04-hardware-authorization.mmd` | KiCad schematics are DRAFT nodes | partial | No V0 to V4 receipts or GATE; ADR-206 |
| Diagram | `diagrams/05-build-dag.mmd` | FW, VERIFY, REL | partial | [EXECUTION-FLOW.md](EXECUTION-FLOW.md#build-dag-diagram-05) |
| Diagram | `diagrams/06-runtime.mmd` | Device subgraph D (S, C, LIM, ACT, RX, OBS); no gateway; FLEET for the web app | partial | [SECURITY-ARCHITECTURE.md](SECURITY-ARCHITECTURE.md#trust-boundaries-and-zones) |
| Diagram | `diagrams/07-update-feedback.mmd` | INC, ISSUE, TEST, TRIAL, COMMIT, REC | partial | [EXECUTION-FLOW.md](EXECUTION-FLOW.md#update-and-feedback-loop-diagram-07) |
| Diagram | `diagrams/08-qualification-lanes.mmd` | Before E0 (G0) | not implemented | [EXECUTION-FLOW.md](EXECUTION-FLOW.md#qualification-lanes-diagram-08) |
| Diagram | `diagrams/09-storage-and-silicon.mmd` | NOR or on-chip flash to STORE; BOOT "qualified upstream boot" (MCUboot) | partial | Fixed partitions in [DATA-FLOW.md](DATA-FLOW.md#persistence); no target boot ADR |
| Diagram | `baseline/diagrams/01-system.mmd`, `02-hardware.mmd` | S, C, D, P (01); MCU, SEN, PWM, OUT, PRO (02) | partial | TENS path; no protection hardware |
| Diagram | `baseline/diagrams/03-storage.mmd` | N (NOR) to PART | partial | Zephyr flash map partitions |
| Diagram | `baseline/diagrams/04-daemon-readiness.mmd` | None | not applicable | Gateway daemons |
| Diagram | `baseline/diagrams/05-update.mmd` | Trial, Confirmed, Recovery | partial | MCUboot test upgrade and confirm; not run |
| Diagram | `baseline/diagrams/06-control-authority.mmd` | BOOT, READY, ACTIVE, PROTECTIVE for the TENS output | partial | Session states in code; no explicit protective state or lease |
| Diagram | `baseline/diagrams/07-engineering.mmd`, `08-gates.mmd` | Q (requirements and hazards) to V (review and CI); G0 | partial | Risk file and CI host tests; no HIL, release or signer |
| Stage | 1 to 12 | Not named in any stage table | partial (stages 1, 3, 4, 5, 8, 11, 12 have local material) | [EXECUTION-FLOW.md](EXECUTION-FLOW.md#place-in-the-end-to-end-flow) |
| Contract | EC01 product intent envelope | Would be producer (product team) | not implemented | `ebuild.config` is not EC01 |
| Contract | EC02 target capability record | Not producer | not implemented | Devices not registered with a target owner |
| Contract | EC03, EC04 hardware validation and HSI | Consumer (through the hardware home) | not implemented | ADR-206; EI34 |
| Contract | EC06 test receipt | Producer ("domain owners") | not implemented | [eos-health#116](https://github.com/embeddedos-org/eos-health/issues/116); EI28 |
| Contract | EC07 component release | Producer ("each producer repository") | not implemented | No release; EI27 |
| Contract | EC09 programming and installation | Consumer | not implemented as designed | Local OTA and programming scripts |
| Contract | EC10, EC17, EC18 observation, status, time | Producer if EI31 so decides | not implemented | Local packed structs ([DATA-FLOW.md](DATA-FLOW.md#device-formats-firmware)) |
| Contract | EC11 model bundle | Consumer if a model is used | not implemented | Inference hook only |
| Contract | EC15, EC16 boot handoff and image format | Consumer | not implemented as designed | Upstream MCUboot via Zephyr; local header writer |
| Contract | EC05, EC08, EC12 to EC14, EC19 | None | not applicable | Build plan, stack lock, support record, web bridge, agent, media buffer |

## Organisation ADRs

| ADR | Relation | Ratification status in this repository |
| --- | --- | --- |
| [ADR-206](https://github.com/embeddedos-org/.github/blob/master/decisions/ADR-206-hardware-silicon-and-low-level-homes.md) Hardware, silicon and low-level homes | Reference (ref), per the adoption map | Not started: there is no `decisions/` directory at c258468, so `decisions/RATIFY-ADR-206.md` does not exist (step listed in [eos-health#106](https://github.com/embeddedos-org/eos-health/issues/106)) |
| [ADR-208](https://github.com/embeddedos-org/.github/blob/master/decisions/ADR-208-typed-evidence-per-target-operation-and-artifact.md) Typed evidence per exact target, operation and artifact | Reference (ref), per the adoption map | Not started: `decisions/RATIFY-ADR-208.md` does not exist (step listed in [eos-health#106](https://github.com/embeddedos-org/eos-health/issues/106)) |

Other organisation ADRs are cited in the target-state sections for the constraints they place on eos-health but are not ratified here: [ADR-204](https://github.com/embeddedos-org/.github/blob/master/decisions/ADR-204-two-entry-journeys-and-three-release-scopes.md) (release scope, open under EI31), [ADR-205](https://github.com/embeddedos-org/.github/blob/master/decisions/ADR-205-separate-draft-evidence-generation-signing-and-field-authority.md) (separate evidence, signing, factory programming and field installation) and [ADR-207](https://github.com/embeddedos-org/.github/blob/master/decisions/ADR-207-runtime-domains-trust-zones-and-local-control-authority.md) (trust zones Z0 to Z6, local control authority, identity from eSec).

## Contracts produced and consumed

The [contract index](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/contracts/contract-index.csv) (EC01 to EC19) does not name eos-health in any row; EI29 lists "domain-package outputs" among interfaces with no row. The full per-contract status is in the traceability table above. Summary:

| Contract | How it applies | Status in eos-health |
| --- | --- | --- |
| EC06 Test receipt | Producer is "EoSim + domain owners"; EI16, EI18 and EI28 reference EC06 | Not produced. Reports are Markdown and JSON files without the EC06 fields (see [DATA-FLOW.md](DATA-FLOW.md)) |
| EC07 Component release | Producer is "each producer repository"; EI16 and EI27 reference EC07 | Not produced. No tag, GitHub release, component manifest or build-generated SBOM exists (see [EXECUTION-FLOW.md](EXECUTION-FLOW.md)) |
| EC09 Programming and installation | Adoption action "OTA through eFirmware and eBoot"; producers are eFirmware and eBoot | Not consumed. Programming and OTA are repository-local scripts and modules (see [COMPONENT-DESIGN.md](COMPONENT-DESIGN.md)) |
| EC16 Firmware image format | Producers are eBoot tools and eFirmware tools | Not consumed. `firmware/build-system/eos_release.py` writes its own MCUboot-style header and manifest |
| EC03 and EC04 Hardware validation, hardware/software interface | Adoption action "register hardware in ePhysicalAI-PCB-Hardware-Designs" (ADR-206) | Not consumed. KiCad schematics live in this repository |
| EC10, EC17, EC18 Observation, status, time | EI31 decides whether domain devices must use them | Not produced. Repository-local packed structs |
| EC11 Model bundle | Applies if the fusion model is used | Not consumed. Inference hook only |

## Backlog items owned

| Item | Title | GitHub issue | eos-health role |
| --- | --- | --- | --- |
| EI16 | Claims and evidence cleanup | [.github#57](https://github.com/embeddedos-org/.github/issues/57) | Co-owner. Source refs include EH-01 and EH-03. Acceptance includes correcting false compliance and safety documents, retitling "Production Ready" or "Production Release" status, and using the org maturity scale with linked evidence |
| EI18 | Evidence store and CI hygiene | [.github#58](https://github.com/embeddedos-org/.github/issues/58) | Co-owner. Acceptance names eos-health for removing about 236 MB of committed large media with owner approval, and requires all lanes to stay inside the allowlisted workflow files |
| EI27 | Component release-lane conformance | [.github#60](https://github.com/embeddedos-org/.github/issues/60) | Co-owner. One tag-triggered `release.yml`, tag equals version source, checksums, SBOM, provenance and EC07 manifest |
| EI28 | Typed results and not-run reporting in component repositories | [.github#61](https://github.com/embeddedos-org/.github/issues/61) | Co-owner. Placeholder, stub and all-skipped suites reported as not run; typed results per target and artifact |
| EI30 | Trust-zone and plane placement for unplaced components | [.github#62](https://github.com/embeddedos-org/.github/issues/62) | Co-owner. Acceptance lists "L10 domain packages and their cloud web services" |
| EI31 | Domain-package (L10) integration path | [eos-health#114](https://github.com/embeddedos-org/eos-health/issues/114) | Primary. Integration with eos L2 to L5 owners, release scope (ADR-204), EC10, EC17 and EC18 use, allocation of register H11 and V1029, EoSim HIL plan |
| EI35 | Licence and version metadata consistency | [eOffice#142](https://github.com/embeddedos-org/eOffice/issues/142) | Co-owner. One licence statement and one version source per repository |

Related open issues in this repository that the gaps tables cite: [#101](https://github.com/embeddedos-org/eos-health/issues/101) (consolidate CI workflows, approval-gated PR CI), [#124](https://github.com/embeddedos-org/eos-health/issues/124) (fork PR runs awaiting approval; ztest suite in no workflow), [#116](https://github.com/embeddedos-org/eos-health/issues/116) (EC06 receipts), [#98](https://github.com/embeddedos-org/eos-health/issues/98), [#97](https://github.com/embeddedos-org/eos-health/issues/97) and [#126](https://github.com/embeddedos-org/eos-health/issues/126) to [#129](https://github.com/embeddedos-org/eos-health/issues/129) (datasheet, paper and regulatory figures), [#95](https://github.com/embeddedos-org/eos-health/issues/95) (OpenAPI server and OAuth URLs).

## Repository-local ADRs and design documents

There are no repository-local ADRs: no `docs/adr/` or `decisions/` directory exists at c258468, and the decision table in [`MEMORY.md`](../../MEMORY.md) reads "None recorded yet". The adoption issue asks for `decisions/RATIFY-ADR-206.md` and `decisions/RATIFY-ADR-208.md`. The design documents already in the repository are reconciled with this set below.

| Document | What it describes | Relation to this set | Tracked by |
| --- | --- | --- | --- |
| [`firmware/shared/README.md`](../../firmware/shared/README.md) | Ten-module shared library on Zephyr 3.6 with MCUboot, memory map, thread priorities, eBuild commands, "eBuild release artifact generation and signing" | Conflict: modules and build system absent; signing by the build tool conflicts with ADR-205 decision 1 (separate signer) | EI16; gap below |
| [`devices/health-band-neuro/firmware/README.md`](../../devices/health-band-neuro/firmware/README.md) | Band firmware layers, sEMG and TENS controller, display driver | Partly superseded: the code has no display driver or sensor layer; this set describes the code | Gap below |
| [`devices/health-key-ultra/firmware/README.md`](../../devices/health-key-ultra/firmware/README.md) | Key firmware on "nRF5 SDK v17.1.0 or Zephyr RTOS v3.x" | Conflict with the sketches (Zephyr) and the SBOM document (nRF Connect SDK) | [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117) (platform item) |
| [`devices/health-band-neuro/HEALTH_BAND_Neuro_Standalone_Architecture.md`](../../devices/health-band-neuro/HEALTH_BAND_Neuro_Standalone_Architecture.md) (identical copy in `hardware/`) and the band EE, CAD and PCB READMEs | Hardware architecture intent | Agrees as requirements input; superseded as a hardware record by ePhysicalAI-PCB-Hardware-Designs (ADR-206) | [eos-health#106](https://github.com/embeddedos-org/eos-health/issues/106) |
| [`devices/health-ring/README.md`](../../devices/health-ring/README.md), [`devices/health-lab/README.md`](../../devices/health-lab/README.md), [`devices/health-band-neuro/README.md`](../../devices/health-band-neuro/README.md), [`devices/health-key-ultra/README.md`](../../devices/health-key-ultra/README.md) and the per-device roadmaps in `devices/*/roadmap/` | Device concepts, hardware tiers, "Firmware Architecture" source trees, build and flash instructions, plans | Agrees as requirements input. Partly superseded: the ring and lab "Firmware Architecture" sections list source files such as `src/sensors/ecg.c`, while `devices/health-ring/firmware/src/` and `devices/health-lab/firmware/src/` hold only `.gitkeep`; the HEALTH-KEY ULTRA README points to `firmware/FLASHING_GUIDE.md`, which does not exist under `devices/health-key-ultra/` | Gap below |
| [`devices/health-band-neuro/firmware/FLASHING_GUIDE.md`](../../devices/health-band-neuro/firmware/FLASHING_GUIDE.md), [`firmware/shared/factory-test/PRODUCTION_FLASHING_GUIDE.md`](../../firmware/shared/factory-test/PRODUCTION_FLASHING_GUIDE.md), [`prototype/hardware-l3/PRODUCTION_FLASHING_WALKTHROUGH.md`](../../prototype/hardware-l3/PRODUCTION_FLASHING_WALKTHROUGH.md), [`firmware/shared/health-algorithms/CALIBRATION_PROCEDURES.md`](../../firmware/shared/health-algorithms/CALIBRATION_PROCEDURES.md) | eBuild, J-Link, USB DFU and BLE OTA programming; production flashing, provisioning, calibration and factory test | Conflict: programming and installation belong to eFirmware and the EC09 programming contract (register HW16; ADR-205), and the procedures assume an eBuild flow that no file in the repository runs. `PRODUCTION_FLASHING_GUIDE.md` says the image is signed "by CI/CD pipeline", but no workflow signs (`firmware-test.yml` has only `host-tests` and `firmware-elf-gap`); the only signing code is the local [`firmware/build-system/eos_release.py`](../../firmware/build-system/eos_release.py) | [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117) (programming-path item); gap below |
| [`apps/mobile/HEALTH_HUB_ARCHITECTURE.md`](../../apps/mobile/HEALTH_HUB_ARCHITECTURE.md), [`apps/mobile/PAIRING_FLOW_SPECIFICATION.md`](../../apps/mobile/PAIRING_FLOW_SPECIFICATION.md), [`apps/mobile/README.md`](../../apps/mobile/README.md) | Phone app with TENS control, firmware check and OTA (screens S10 and S11) | Conflict: phone-initiated stimulation and OTA have no authority path in ADR-207 and flows F18, F28, F30; OTA belongs to eFirmware | Gap in [SECURITY-ARCHITECTURE.md](SECURITY-ARCHITECTURE.md#gaps); [eos-health#106](https://github.com/embeddedos-org/eos-health/issues/106) |
| [`apps/mobile/docs/app_architecture.md`](../../apps/mobile/docs/app_architecture.md), [`apps/mobile/docs/mobile_app_ui.md`](../../apps/mobile/docs/mobile_app_ui.md) | "eHealth365" app, React Native 0.73+ | Conflict with the other mobile documents (product name, framework version) | Gap below |
| [`apps/web/README.md`](../../apps/web/README.md), [`apps/web/references/periodic-updates.md`](../../apps/web/references/periodic-updates.md) | Web-app template guide and scheduled-job reference | Agrees (template documentation; scheduled jobs unused) | None |
| [`docs/README.md`](../README.md) | Documentation index and architecture overview | Conflict: links absent device folders and empty sections | [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117) |
| [`docs/zephyr-lts-watch.md`](../zephyr-lts-watch.md) | Input to the open Zephyr-versus-bare-metal decision | Agrees; the decision itself is not recorded and depends on EI31 | EI31 |
| [`docs/CONTRIBUTING-zephyr.md`](../CONTRIBUTING-zephyr.md) | Zephyr environment and `native_sim` builds | Agrees | None |
| [`docs/RELIABILITY_SPECIFICATIONS.md`](../RELIABILITY_SPECIFICATIONS.md), [`docs/HIPAA_AND_FDA_COMPLIANCE.md`](../HIPAA_AND_FDA_COMPLIANCE.md) | Reliability targets; compliance plan | Claims without evidence | EI16 |
| [`regulatory/software-lifecycle/IEC62304_TRACEABILITY_MATRIX.md`](../../regulatory/software-lifecycle/IEC62304_TRACEABILITY_MATRIX.md), [`regulatory/software-lifecycle/IEC62304_SOFTWARE_LIFECYCLE.md`](../../regulatory/software-lifecycle/IEC62304_SOFTWARE_LIFECYCLE.md), [`regulatory/risk-management/ISO14971_RISK_MANAGEMENT_FILE.md`](../../regulatory/risk-management/ISO14971_RISK_MANAGEMENT_FILE.md) | Software classes, requirement-to-code-to-test trace, risk controls | Conflict: the matrix maps requirements to source files that do not exist (for example `firmware/health-band-neuro/src/tens/tens_safety.c`), and the risk controls are not traced to the code that exists | Gap below; EI16 |
| [`regulatory/sbom/SBOM_THREAT_MODEL_VDP.md`](../../regulatory/sbom/SBOM_THREAT_MODEL_VDP.md), [`regulatory/sbom/CYCLONEDX_SBOM.json`](../../regulatory/sbom/CYCLONEDX_SBOM.json) | SBOM, threat model and disclosure policy | Conflict: SBOM versions disagree with the manifests | Gap in [DATA-FLOW.md](DATA-FLOW.md#gaps) |
| [`academic/white-papers/EOS_HEALTH_ECOSYSTEM_White_Paper.md`](../../academic/white-papers/EOS_HEALTH_ECOSYSTEM_White_Paper.md) | Ecosystem vision | Claims document; not a design record | EI16 |
| [`PRODUCT_MATURITY_ROADMAP.md`](../../PRODUCT_MATURITY_ROADMAP.md), [`roadmap/README.md`](../../roadmap/README.md), [`TODO.md`](../../TODO.md) | Maturity and plan | Conflict: firmware and algorithms marked complete | EI16 |
| [`VERIFY.md`](../../VERIFY.md), [`TESTING.md`](../../TESTING.md), [`QUALITY.md`](../../QUALITY.md), [`SECURITY-STANDARDS.md`](../../SECURITY-STANDARDS.md), [`ORCHESTRATION.md`](../../ORCHESTRATION.md), [`MODES.md`](../../MODES.md), [`.ai/`](../../.ai/architect.md) | Verification states, testing, quality, security and agent workflow rules | Agrees with ADR-205 (implementer does not approve) and ADR-208 (not-run is not a pass) | None |

## Organisation design

- Package: <https://github.com/embeddedos-org/.github/tree/master/docs/ecosystem>
- End-to-end flow: <https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/end-to-end-flow.md>
- Adoption issue: [eos-health#106](https://github.com/embeddedos-org/eos-health/issues/106)
- Backlog issues: [EI16 .github#57](https://github.com/embeddedos-org/.github/issues/57), [EI18 .github#58](https://github.com/embeddedos-org/.github/issues/58), [EI27 .github#60](https://github.com/embeddedos-org/.github/issues/60), [EI28 .github#61](https://github.com/embeddedos-org/.github/issues/61), [EI30 .github#62](https://github.com/embeddedos-org/.github/issues/62), [EI31 eos-health#114](https://github.com/embeddedos-org/eos-health/issues/114), [EI35 eOffice#142](https://github.com/embeddedos-org/eOffice/issues/142)

The package links resolve once embeddedos-org/.github pull request 44 merges; until then the package is on branch `docs/ecosystem-v10-2-1`.

## How to keep the set current

1. Re-verify every "Current state" section against the default branch when a pull request changes a cited path, and update the "Last verified against" line in each file to the new commit. The default branch has moved past c258468 (for example the commit that closed [#115](https://github.com/embeddedos-org/eos-health/issues/115) adds Python and web suites to CI); the next refresh must re-verify the CI rows.
2. Keep current state and target state separate. Current state cites a repository path; target state cites an ADR, contract (EC), backlog item (EInn) or open decision (OD-n).
3. When a subsystem is added or removed, update the [coverage table](#subsystem-coverage) and its subsection in [COMPONENT-DESIGN.md](COMPONENT-DESIGN.md#subsystem-detail); when a design flow changes, update the [traceability table](#design-flow-traceability).
4. When a gap is closed, remove its row and link the closing pull request in the commit message; when a new gap is found, add a row with its tracking item or "untracked" and open an issue for it.
5. Do not add claims of compliance, certification, production readiness, coverage or release unless the repository holds the evidence and the file cites it (ADR-208, EI16).
6. Run `npx -y markdownlint-cli2 "docs/architecture/*.md"` with the organisation configuration and parse the Mermaid blocks before opening the pull request.

## Gap tracking

The gaps in this set that no existing backlog item covered are tracked in [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117) (one checklist; P1 gaps have their own linked issues). Organisation-level gaps found in the same pass became backlog items EI27 to EI35 in the [ecosystem backlog](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/backlog/ecosystem-backlog.yaml). Gaps found in the second pass (2026-12-16, design-flow traceability) are in the "Second pass" section of [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117); those whose fix belongs in the organisation design are tracked there by EI36 to EI40 in the [ecosystem backlog](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/backlog/ecosystem-backlog.yaml) or by open decisions OD-13 to OD-16 ([open decisions](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/open-decisions.md)).

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| No ADR directory or reference records for ADR-206 and ADR-208 | No `decisions/` or `docs/adr/` directory at c258468 | [eos-health#106](https://github.com/embeddedos-org/eos-health/issues/106) |
| No CODEOWNERS file names an owner for the repository or its areas, which G0 needs (named owner per inventory entry; owners are open decision OD-7) | No `CODEOWNERS` at the repository root or in `.github/` | [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117) |
| The domain package appears in no design diagram, flow stage, contract row or release scope | Traceability table above; end-to-end flow finding 29 | EI31 ([eos-health#114](https://github.com/embeddedos-org/eos-health/issues/114)) |
| Domain safety register entries H09 and V1021 have no traced hazard-to-control-to-test chain for the stimulation output: the IEC 62304 traceability matrix maps requirements to source files that do not exist, and the ISO 14971 risk controls are not linked to the code that exists or to any test | [`regulatory/software-lifecycle/IEC62304_TRACEABILITY_MATRIX.md`](../../regulatory/software-lifecycle/IEC62304_TRACEABILITY_MATRIX.md) (for example `firmware/health-band-neuro/src/tens/tens_safety.c`, absent); [`regulatory/risk-management/ISO14971_RISK_MANAGEMENT_FILE.md`](../../regulatory/risk-management/ISO14971_RISK_MANAGEMENT_FILE.md) HBN rows; [`firmware/health-band-neuro/algorithms/tens_controller.c`](../../firmware/health-band-neuro/algorithms/tens_controller.c) | tracked in [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117) |
| In-repository design documents conflict with org ADR-205, with the code and with each other: the shared firmware README assigns release signing to the build tool; the production flashing guide says CI signs images although no workflow signs; the band firmware README and the ring and lab READMEs describe source trees that are absent; the HEALTH-KEY ULTRA README links a flashing guide that does not exist; the mobile documents disagree on product name and framework version | [`firmware/shared/README.md`](../../firmware/shared/README.md) ("eBuild release artifact generation and signing"); [`devices/health-band-neuro/firmware/README.md`](../../devices/health-band-neuro/firmware/README.md); [`firmware/shared/factory-test/PRODUCTION_FLASHING_GUIDE.md`](../../firmware/shared/factory-test/PRODUCTION_FLASHING_GUIDE.md) ("done by CI/CD pipeline"); [`devices/health-ring/README.md`](../../devices/health-ring/README.md) "Firmware Architecture"; [`devices/health-key-ultra/README.md`](../../devices/health-key-ultra/README.md) (`firmware/FLASHING_GUIDE.md`); [`apps/mobile/docs/app_architecture.md`](../../apps/mobile/docs/app_architecture.md) against [`apps/mobile/HEALTH_HUB_ARCHITECTURE.md`](../../apps/mobile/HEALTH_HUB_ARCHITECTURE.md) | tracked in [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117) |
