# eos-health: execution flow

- Status: Proposed
- Last verified against: `main` at `c258468`
- Organisation design: EoS v10.2.1 (`embeddedos-org/.github`, `docs/ecosystem/`)

## Entry points

| Entry point | Path | How it runs |
| --- | --- | --- |
| Web server | `apps/web/server/_core/index.ts` | `pnpm` script; refuses to start without a 32-byte `JWT_SECRET` on PR #107 (not yet on `main`) |
| Host firmware tests | `firmware/health-band-neuro/tests`, `firmware/shared/tests`, `devices/health-band-neuro/firmware` | CMake build and CTest-style runs in CI |
| Release tool | `firmware/build-system/eos_release.py` | Python script |
| Verification | `verification/run_all_checks.py`, `verification/run_l2_verification.py` | Python scripts |
| Simulation | `simulation/**/*.py` | Python scripts |

## CI flow

`.github/workflows/firmware-test.yml` (named "CI — eos-health") runs on pushes to
`master`, `main`, `develop` and `v*` tags, and on pull requests to `master` and `main`.

```mermaid
sequenceDiagram
  participant PR as Push or pull request
  participant HT as host-tests (3 matrix entries)
  participant EG as firmware-elf-gap
  PR->>HT: configure, build, run unit tests
  HT->>HT: assert expected test count and clean working tree
  PR->>EG: request ELF, must fail naming missing sources
```

- `host-tests` checks each tree's expected test count. The counts are set in the
  workflow (4, 2 and 1).
- `firmware-elf-gap` asserts that the ELF build fails and names the missing sources.

The workflow does not run the Python simulation or verification scripts, and does
not build firmware for a device target.

## Place in the end-to-end flow

Stages in [end-to-end-flow.md](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/end-to-end-flow.md)
that this repository reaches: design and host verification only. It has no release
or device stage.

## Current state

As described above.

## Target state (v10.2.1)

- Evidence per ADR-208; allowlisted workflow files only (`ci.yml`, `pr-policy.yml`,
  and others listed in the ADR register). This repository's workflow is
  `firmware-test.yml`, which is not on that list (EI18).
- CI hygiene per EI18.

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| Workflow file name is not on the allowlist | `.github/workflows/firmware-test.yml` | EI18 |
| Simulation and verification scripts are not run in CI | no job in `firmware-test.yml` | untracked |
