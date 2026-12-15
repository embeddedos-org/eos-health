# eos-health reference record: ADR-206

## Status

| Field | Value |
| --- | --- |
| References | Org ADR-206 (eos-health is a reference repository, not a required ratifier) |
| ADR text | [ADR-206](https://github.com/embeddedos-org/.github/blob/docs/ecosystem-v10-2-1/decisions/ADR-206-hardware-silicon-and-low-level-homes.md) on branch `docs/ecosystem-v10-2-1`; pin to a `.github` commit before acceptance |
| Local status | **Pending.** Not accepted and not rejected |
| Date | Not set |
| Deciders | TBD at G0: maintainers of the ratifying repositories (per `decisions/README.md` in `.github`) |

This record is a draft for the eos-health maintainers. It does not accept ADR-206.

## Repository-specific consequences

1. Hardware for HEALTH-RING and HEALTH-LAB is registered in
   `ePhysicalAI-PCB-Hardware-Designs` (adoption action for eos-health). Until that
   happens, the KiCad files under `devices/health-ring/hardware/` and
   `devices/health-lab/hardware/` are the only hardware record here.
2. The repository's README says the ePhysicalAI repository holds "earlier CAD designs"
   that this repository supersedes. That statement conflicts with item 1 and needs a
   maintainer decision before either wording is kept.

## Verification

- Local check: none defined for this record. The check that would verify it is not
  in this repository (NOT RUN).

## Backlog items

- EI16 (claims and evidence cleanup) and EI18 (evidence store and CI hygiene) are
  listed in [docs/architecture/README.md](../docs/architecture/README.md).
