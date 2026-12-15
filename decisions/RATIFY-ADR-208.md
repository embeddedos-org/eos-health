# eos-health reference record: ADR-208

## Status

| Field | Value |
| --- | --- |
| References | Org ADR-208 (eos-health is a reference repository, not a required ratifier) |
| ADR text | [ADR-208](https://github.com/embeddedos-org/.github/blob/docs/ecosystem-v10-2-1/decisions/ADR-208-typed-evidence-per-target-operation-and-artifact.md) on branch `docs/ecosystem-v10-2-1`; pin to a `.github` commit before acceptance |
| Local status | **Pending.** Not accepted and not rejected |
| Date | Not set |
| Deciders | TBD at G0: maintainers of the ratifying repositories (per `decisions/README.md` in `.github`) |

This record is a draft for the eos-health maintainers. It does not accept ADR-208.

## Repository-specific consequences

1. Simulation and verification outputs (`simulation/`, `verification/`, the L2 and
   L3 reports) do not carry the exact target, operation and artifact that ADR-208
   requires. They are design aids and must not be cited as device evidence.
2. A simulation result labelled "PRODUCTION READY" is not evidence under ADR-208. The
   header of `SIMULATION_AND_COMPLIANCE_REPORT.md` was changed in this PR to say so.
3. Typed evidence for a device needs an allowlisted CI job (ADR register: `ci.yml`,
   `pr-policy.yml`, and the others listed there). The current workflow,
   `.github/workflows/firmware-test.yml`, is not on that list (EI18).

## Verification

- Local check: none defined for this record (NOT RUN).

## Backlog items

- EI16 and EI18, listed in [docs/architecture/README.md](../docs/architecture/README.md).
