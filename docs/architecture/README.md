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

The [end-to-end flow](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/end-to-end-flow.md) does not name eos-health in any stage table. Its stages still apply to the device work the repository describes; the mapping is in [EXECUTION-FLOW.md](EXECUTION-FLOW.md#place-in-the-end-to-end-flow).

What the repository holds today (details in [SYSTEM-OVERVIEW.md](SYSTEM-OVERVIEW.md)):

- design notes, patent material and KiCad schematics for four wearable devices under [`devices/`](../../devices);
- shared firmware modules and Zephyr application sketches under [`firmware/`](../../firmware), with host unit tests for the HEALTH-BAND Neuro signal-processing code;
- a React and tRPC web app driven by a server-side device simulator in [`apps/web/`](../../apps/web);
- an OpenAPI definition and client SDKs in [`api/`](../../api);
- Python verification, simulation, prototype bring-up and clinical-analysis scripts in [`verification/`](../../verification), [`simulation/`](../../simulation), [`prototype/`](../../prototype) and [`clinical/analysis/`](../../clinical/analysis);
- regulatory, clinical, patent, academic and branding documents.

```mermaid
flowchart LR
  subgraph EH["eos-health (L10 domain package, research)"]
    DEV["devices/ design notes and KiCad"]
    FW["firmware/ shared modules and sketches"]
    WEB["apps/web (simulated device data)"]
    API["api/ OpenAPI and SDKs"]
    TOOLS["verification/, simulation/, prototype/"]
  end
  PCB["ePhysicalAI-PCB-Hardware-Designs (hardware home, ADR-206)"]
  FWU["eFirmware and eBoot (EC09, EC16)"]
  DEV -. "target: register boards" .-> PCB
  FW -. "target: OTA and image format" .-> FWU
  FW --> TOOLS
  WEB --> API
```

## Audited maturity

**Experimental** (Phase 1 audit, 2026-12-15, as printed in the adoption map). The audit IDs printed for eos-health in the adoption map are EH-01 and EH-03. The repository README also labels itself "Experimental, pre-prototype" ([`README.md`](../../README.md), section "Status"). Other documents in the repository carry stronger status labels; they are listed as claims gaps in [SYSTEM-OVERVIEW.md](SYSTEM-OVERVIEW.md#gaps).

## Document index

| File | Content |
| --- | --- |
| [SYSTEM-OVERVIEW.md](SYSTEM-OVERVIEW.md) | Purpose, scope, context, build and deployment targets |
| [COMPONENT-DESIGN.md](COMPONENT-DESIGN.md) | Components, public interfaces, extension points |
| [DATA-FLOW.md](DATA-FLOW.md) | Sensor records, BLE packets, web data, reports and evidence |
| [DEPENDENCY-GRAPH.md](DEPENDENCY-GRAPH.md) | Toolchains, SDKs, packages, pins, organisation repositories, licences |
| [EXECUTION-FLOW.md](EXECUTION-FLOW.md) | Entry points, firmware and web sequences, CI and release, end-to-end stages |
| [ERROR-HANDLING.md](ERROR-HANDLING.md) | Error codes, timeouts, pass, fail and not-run semantics, recovery |
| [SECURITY-ARCHITECTURE.md](SECURITY-ARCHITECTURE.md) | Assets, trust boundaries, controls present and required |

Existing design documents in the repository are linked from these files, not copied: the shared firmware overview [`firmware/shared/README.md`](../../firmware/shared/README.md), the mobile hub specification [`apps/mobile/HEALTH_HUB_ARCHITECTURE.md`](../../apps/mobile/HEALTH_HUB_ARCHITECTURE.md) and [`apps/mobile/PAIRING_FLOW_SPECIFICATION.md`](../../apps/mobile/PAIRING_FLOW_SPECIFICATION.md), the web app template notes [`apps/web/README.md`](../../apps/web/README.md), the documentation index [`docs/README.md`](../README.md) and the verification rules [`VERIFY.md`](../../VERIFY.md) and [`TESTING.md`](../../TESTING.md).

## Organisation ADRs

| ADR | Relation | Ratification status in this repository |
| --- | --- | --- |
| [ADR-206](https://github.com/embeddedos-org/.github/blob/master/decisions/ADR-206-hardware-silicon-and-low-level-homes.md) Hardware, silicon and low-level homes | Reference (ref), per the adoption map | Not started: there is no `decisions/` directory at c258468, so `decisions/RATIFY-ADR-206.md` does not exist (step listed in [eos-health#106](https://github.com/embeddedos-org/eos-health/issues/106)) |
| [ADR-208](https://github.com/embeddedos-org/.github/blob/master/decisions/ADR-208-typed-evidence-per-target-operation-and-artifact.md) Typed evidence per exact target, operation and artifact | Reference (ref), per the adoption map | Not started: `decisions/RATIFY-ADR-208.md` does not exist (step listed in [eos-health#106](https://github.com/embeddedos-org/eos-health/issues/106)) |

Other organisation ADRs are cited in the target-state sections for the constraints they place on eos-health but are not ratified here: [ADR-205](https://github.com/embeddedos-org/.github/blob/master/decisions/ADR-205-separate-draft-evidence-generation-signing-and-field-authority.md) (separate evidence, signing, factory programming and field installation) and [ADR-207](https://github.com/embeddedos-org/.github/blob/master/decisions/ADR-207-runtime-domains-trust-zones-and-local-control-authority.md) (trust zones Z0 to Z6 and local control authority).

## Contracts produced and consumed

The [contract index](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/contracts/contract-index.csv) (EC01 to EC19) does not name eos-health by name in any row. These rows apply to it through a generic producer or consumer, or through the adoption actions:

| Contract | How it applies | Status in eos-health |
| --- | --- | --- |
| EC06 Test receipt | Producer is "EoSim + domain owners"; EI16 and EI18 reference EC06 | Not produced. Reports are Markdown and JSON files without the EC06 fields (see [DATA-FLOW.md](DATA-FLOW.md)) |
| EC07 Component release | Producer is "each producer repository"; EI16 references EC07 | Not produced. No tag, GitHub release, component manifest or SBOM exists (see [EXECUTION-FLOW.md](EXECUTION-FLOW.md)) |
| EC09 Programming and installation | Adoption action "OTA through eFirmware and eBoot"; producers are eFirmware and eBoot | Not consumed. Programming and OTA are repository-local scripts and modules (see [COMPONENT-DESIGN.md](COMPONENT-DESIGN.md)) |
| EC16 Firmware image format | Producers are eBoot tools and eFirmware tools | Not consumed. `firmware/build-system/eos_release.py` writes its own image header and manifest |
| EC03 and EC04 Hardware validation, hardware/software interface | Adoption action "register hardware in ePhysicalAI-PCB-Hardware-Designs" (ADR-206) | Not consumed. KiCad schematics live in this repository |

## Backlog items owned

| Item | Title | GitHub issue | eos-health role |
| --- | --- | --- | --- |
| EI16 | Claims and evidence cleanup | [.github#57](https://github.com/embeddedos-org/.github/issues/57) | Co-owner. Source refs include EH-01 and EH-03. Acceptance includes correcting false compliance and safety documents, retitling "Production Ready" or "Production Release" status, and using the org maturity scale with linked evidence |
| EI18 | Evidence store and CI hygiene | [.github#58](https://github.com/embeddedos-org/.github/issues/58) | Co-owner. Acceptance names eos-health for removing about 236 MB of committed large media with owner approval, and requires all lanes to stay inside the allowlisted workflow files |

Related open issues in this repository that the gaps tables cite: [#101](https://github.com/embeddedos-org/eos-health/issues/101) (consolidate CI workflows, approval-gated PR CI), [#98](https://github.com/embeddedos-org/eos-health/issues/98) and [#97](https://github.com/embeddedos-org/eos-health/issues/97) (datasheet figures), [#95](https://github.com/embeddedos-org/eos-health/issues/95) (OpenAPI server and OAuth URLs).

## Repository-local ADRs

None. The repository has no `docs/adr/` or `decisions/` directory at c258468. The adoption issue asks for `decisions/RATIFY-ADR-206.md` and `decisions/RATIFY-ADR-208.md`.

## Organisation design

- Package: <https://github.com/embeddedos-org/.github/tree/master/docs/ecosystem>
- End-to-end flow: <https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/end-to-end-flow.md>
- Adoption issue: [eos-health#106](https://github.com/embeddedos-org/eos-health/issues/106)
- Backlog issues: [EI16 .github#57](https://github.com/embeddedos-org/.github/issues/57), [EI18 .github#58](https://github.com/embeddedos-org/.github/issues/58)

The package links resolve once embeddedos-org/.github pull request 44 merges; until then the package is on branch `docs/ecosystem-v10-2-1`.

## How to keep the set current

1. Re-verify every "Current state" section against the default branch when a pull request changes a cited path, and update the "Last verified against" line in each file to the new commit.
2. Keep current state and target state separate. Current state cites a repository path; target state cites an ADR, contract (EC), backlog item (EInn) or open decision (OD-n).
3. When a gap is closed, remove its row and link the closing pull request in the commit message; when a new gap is found, add a row with its tracking item or "untracked" and open an issue for it.
4. Do not add claims of compliance, certification, production readiness, coverage or release unless the repository holds the evidence and the file cites it (ADR-208, EI16).
5. Run `npx -y markdownlint-cli2 "docs/architecture/*.md"` with the organisation configuration before opening the pull request.

## Gap tracking

The gaps in this set that no existing backlog item covered are tracked in [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117) (one checklist; P1 gaps have their own linked issues). Organisation-level gaps found in the same pass became backlog items EI27 to EI35 in the [ecosystem backlog](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/backlog/ecosystem-backlog.yaml).

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| No ADR directory or reference records for ADR-206 and ADR-208 | No `decisions/` or `docs/adr/` directory at c258468 | [eos-health#106](https://github.com/embeddedos-org/eos-health/issues/106) |
| No CODEOWNERS file names an owner for the repository or its areas, which G0 needs (named owner per inventory entry; owners are open decision OD-7) | No `CODEOWNERS` at the repository root or in `.github/` | [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117) |
