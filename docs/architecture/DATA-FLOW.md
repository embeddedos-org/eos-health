# eos-health: data flow

- Status: Proposed
- Last verified against: `main` at `c258468`
- Organisation design: EoS v10.2.1 (`embeddedos-org/.github`, `docs/ecosystem/`)

## Data objects

| Object | Where it is defined | Format |
| --- | --- | --- |
| Sensor and algorithm results (ECG, SpO₂, BP, glucose) | `firmware/shared/health-algorithms/` | C structs in source |
| Provisioning records | `firmware/shared/provisioning/` | C source |
| Buffered samples | `firmware/shared/data-buffer/` | Ring buffer, tested with Zephyr ztest |
| API resources | `api/openapi/eos-health-api.yaml` | OpenAPI schema |
| Simulated device stream | `apps/web/server/simulation.ts` | Server-side simulation |
| Verification and simulation outputs | `verification/corner_case_report.json`, `simulation/ebuild/results/` | JSON |

No cross-repository contract ID (EC01 to EC19) is cited by this repository's code.

## Flow

```mermaid
flowchart LR
  sensor["Sensor (not in repo)"] --> fw["firmware/shared (planned path)"]
  fw -- "BLE (planned)" --> app["apps/mobile (spec)"]
  sim["apps/web/server/simulation.ts"] --> web["apps/web UI"]
  web --> api["api/ (OpenAPI)"]
```

The solid arrows exist in code. The planned BLE arrow does not, because the mobile
app has no source code (see [SYSTEM-OVERVIEW.md](SYSTEM-OVERVIEW.md)).

## Persistence

- Web app: `apps/web/server/db.ts` (storage is not described further here).
- Firmware: `firmware/shared/data-buffer/` is an in-memory ring buffer.

## Provenance and evidence records

- Simulation and verification results are written to `simulation/` and
  `verification/` outputs. These are design aids, not device evidence.
- No record in this repository is an ADR-205 or ADR-208 signed evidence record.

## Current state

As described above. Each path listed exists on `main` at `c258468`.

## Target state (v10.2.1)

- Evidence records per ADR-208: each result names its exact target, operation and
  artifact, and a timeout or stub is never a pass.
- Hardware and OTA records move to `ePhysicalAI-PCB-Hardware-Designs` and eFirmware.

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| No typed evidence record per ADR-208 | no such record in `verification/` or `simulation/` | eos-health#106, EI18 |
| Mobile to device path has no code | `apps/mobile/src/` is empty | README "Status" table |
