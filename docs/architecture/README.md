# eos-health: architecture document index

- Status: Proposed
- Last verified against: `main` at `c258468` (the commit this branch was cut from)
- Organisation design: EoS v10.2.1 (`embeddedos-org/.github`, `docs/ecosystem/`)

## Role in the ecosystem

Health domain package (layer L10), research. Audited maturity (Phase 1, 2026-12-15):
Experimental. The repository's own status table in [README.md](../../README.md#status)
says the same thing: nothing here is a medical device, and none of it has been built
as hardware, clinically tested, cleared or certified.

## Document index

| File | Contents |
| --- | --- |
| [SYSTEM-OVERVIEW.md](SYSTEM-OVERVIEW.md) | Purpose, scope, context, current and target state |
| [COMPONENT-DESIGN.md](COMPONENT-DESIGN.md) | Devices, firmware trees, apps, API, simulation and verification tools |
| [DATA-FLOW.md](DATA-FLOW.md) | Planned device-to-app data path and the evidence records the repository produces |
| [DEPENDENCY-GRAPH.md](DEPENDENCY-GRAPH.md) | Build and runtime dependencies and where they are pinned |
| [EXECUTION-FLOW.md](EXECUTION-FLOW.md) | Entry points, the CI workflow and what it runs |
| [ERROR-HANDLING.md](ERROR-HANDLING.md) | How failures are reported; the pass, fail and not-run rules |
| [SECURITY-ARCHITECTURE.md](SECURITY-ARCHITECTURE.md) | Trust boundaries and controls present today |

## Organisation ADRs

| ADR | Title | Relation for this repository | Local record |
| --- | --- | --- | --- |
| ADR-206 | Hardware, silicon and low-level homes | Reference (ref) | [decisions/RATIFY-ADR-206.md](../../decisions/RATIFY-ADR-206.md), pending |
| ADR-208 | Typed evidence per exact target, operation and artifact | Reference (ref) | [decisions/RATIFY-ADR-208.md](../../decisions/RATIFY-ADR-208.md), pending |

Both ADRs are Proposed on the organisation register. Neither is accepted.

## Backlog items this repository owns

| Item | Title | Role | Issue |
| --- | --- | --- | --- |
| EI16 | Claims and evidence cleanup | Co-owner | [embeddedos-org/.github#57](https://github.com/embeddedos-org/.github/issues/57) |
| EI18 | Evidence store and CI hygiene | Co-owner | [embeddedos-org/.github#58](https://github.com/embeddedos-org/.github/issues/58) |

Adoption issue: [eos-health#106](https://github.com/embeddedos-org/eos-health/issues/106).

## How to keep this set current

Update the file whose subject changes, in the same pull request. Every
current-state statement cites a path that exists on the default branch. When a
statement stops being true, change it or mark it "not verified".

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| Architecture documents were missing before this set | `docs/architecture/` held only `.gitkeep` on `main` at `c258468` | eos-health#106 |
| ADR-206 and ADR-208 records are pending | `decisions/` did not exist on `main` | eos-health#106 |
| Regulatory and "complete" labels in reports outrun the evidence | `SIMULATION_AND_COMPLIANCE_REPORT.md` and `PRODUCT_MATURITY_ROADMAP.md` | EI16 |

## Diagram

```mermaid
flowchart LR
  docs["docs/architecture/ (this set)"] --> dec["decisions/ (ADR-206, ADR-208 records)"]
  docs --> code["devices/, firmware/, apps/, api/, simulation/, verification/"]
```
