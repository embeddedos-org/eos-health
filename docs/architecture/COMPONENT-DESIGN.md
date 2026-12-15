# eos-health: component design

- Status: Proposed
- Last verified against: `main` at `c258468`
- Organisation design: EoS v10.2.1 (`embeddedos-org/.github`, `docs/ecosystem/`)

## Component table

| Component | Path | Responsibility | Owner | State on `main` |
| --- | --- | --- | --- | --- |
| Device designs | `devices/<device>/` | Design notes, patent and academic material per device | this repository | Documents; hardware partial |
| Shared firmware | `firmware/shared/` | BLE manager, OTA, power, crash recovery, data buffer, provisioning, health algorithms | this repository | C sources; no target build recorded |
| Device firmware sketches | `firmware/<device>/src/main/main.c` | Zephyr application sketches | this repository | Not buildable (missing headers) |
| Band signal processing | `devices/health-band-neuro/firmware/`, `firmware/health-band-neuro/` | sEMG, ECG/HRV, EEG filter, GPS NMEA | this repository | Host tests in CI |
| Firmware build | `firmware/build-system/CMakeLists.txt`, `eos_release.py` | CMake build expecting the nRF5 SDK; release tooling | this repository | Tests in `test_eos_release.py` |
| Web app | `apps/web/` | Dashboard over simulated device data | this repository | Runs with `pnpm`; device data simulated |
| Mobile app | `apps/mobile/` | Architecture and pairing documents | this repository | Specification only |
| API contract | `api/openapi/eos-health-api.yaml` | OpenAPI description of the API | this repository | Present; see [SECURITY-ARCHITECTURE.md](SECURITY-ARCHITECTURE.md) |
| SDKs | `api/sdks/python`, `api/sdks/javascript`, `api/sdks/swift` | Client libraries | this repository | Python has tests |
| Simulation | `simulation/` | Python models: ECG front end, PPG/SpO₂, power, signal integrity | this repository | Design aids |
| Verification | `verification/` | L1 static and firmware-structure checks, algorithm tests | this repository | Tests present |
| Prototype tooling | `prototype/` | Bring-up, BLE commissioning, reliability, L3 runner | this repository | Not used on hardware |

## Public interfaces

- HTTP API described by `api/openapi/eos-health-api.yaml`.
- Python SDK entry package `api/sdks/python/eos_health/`.
- BLE GATT profile: specified in `apps/mobile/PAIRING_FLOW_SPECIFICATION.md`; not
  implemented in any device firmware here.

## Component diagram

```mermaid
flowchart TB
  subgraph firmware["firmware/"]
    shared["shared/ (BLE, OTA, power, algorithms)"]
    sketches["<device>/src/main/main.c (sketches)"]
    build["build-system/ (CMake)"]
  end
  subgraph apps["apps/"]
    web["web/ (React, tRPC)"]
    mobile["mobile/ (spec)"]
  end
  api["api/openapi + sdks"]
  shared --> build
  sketches -. "missing headers" .-> build
  web --> api
```

## Extension points

- New device: add `devices/<device>/` with its firmware tree and a `firmware/<device>/`
  sketch. The shared modules are the reuse point.
- New SDK language: add under `api/sdks/` and check it against the OpenAPI file.

## Current state

Summarised in the component table above. The README "Status" table is the
repository's own account of each area and is the reference for maturity words.

## Target state (v10.2.1)

- Hardware registration in `ePhysicalAI-PCB-Hardware-Designs`.
- OTA owned by eFirmware and eBoot; the local `firmware/shared/ota/` module is
  the current code path.

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| Sketches do not build for a device | `firmware/<device>/src/main/main.c` includes missing headers | README "Status" table; CI job `firmware-elf-gap` |
| Shared firmware has no recorded target build | `firmware/build-system/` and CI jobs | untracked |
| OTA target owner differs | `firmware/shared/ota/ota_manager.c` | eos-health#106 |
