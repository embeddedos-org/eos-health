# eos-health: error handling

- Status: Proposed
- Last verified against: `main` at `c258468`
- Organisation design: EoS v10.2.1 (`embeddedos-org/.github`, `docs/ecosystem/`)

## Error model

- Firmware C code returns status values per function; the shared modules are the
  reference (`firmware/shared/`). No single error-code table exists across modules.
- The web server reports errors through tRPC and Express (`apps/web/server/`).
- Python verification scripts exit non-zero on failure (`verification/run_all_checks.py`).

## Pass, fail and not run

The reporting words used by this repository are PASS, FAIL, NOT RUN and UNKNOWN
(the repository's CLAUDE.md, "Reporting"). A check that did not run is NOT RUN, never
PASS. ADR-208 requires the same: a timeout or a stub is never a pass.

Current behaviour that matches the rule:

- `firmware-elf-gap` in `.github/workflows/firmware-test.yml` passes only when the ELF
  build fails and names the missing sources. A silent success would fail the job.
- The host-test job fails when the number of tests run differs from the expected
  count set in the workflow.

Current behaviour that does not match the rule: the simulation and verification
reports are not gated by CI. One report header said "PRODUCTION READY" for simulation
results; this PR changes it (see [SYSTEM-OVERVIEW.md](SYSTEM-OVERVIEW.md), gaps).

## Timeouts and retries

Not described in code for this repository. No retry policy is defined in the CI
workflow.

## Recovery and rollback

Firmware crash recovery is a shared module (`firmware/shared/crash-recovery/`). Its
behaviour was not verified for this document.

## Logging

No central logging scheme across modules was found. Simulation scripts print to
stdout.

## Current state

As described above.

## Target state (v10.2.1)

- Typed evidence per ADR-208: each result names exact target, operation and
  artifact; a stub or timeout is recorded as NOT RUN.
- Gated reporting: reports that claim readiness must cite a passing check.

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| Simulation and verification results are not gated | no CI job runs them | EI18 |
| No timeout or retry policy | no such setting in `.github/workflows/firmware-test.yml` | untracked |
| Crash-recovery behaviour not verified in this document | `firmware/shared/crash-recovery/` | untracked |
