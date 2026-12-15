# eos-health: Execution flow

- Status: Proposed
- Last verified against: main at c258468
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

## Entry points

| Entry point | Kind | Defined in | Runs today |
| --- | --- | --- | --- |
| `CI — eos-health` workflow (jobs `host-tests`, `firmware-elf-gap`) | CI, on push to `master`, `main`, `develop`, tags `v*`, and pull requests to `master` and `main` | [`.github/workflows/firmware-test.yml`](../../.github/workflows/firmware-test.yml) | Yes; run for c258468 concluded "success" on 2026-12-14 (GitHub Actions run list) |
| `Linked issue policy` workflow | CI, on pull request events | [`.github/workflows/linked-issue.yml`](../../.github/workflows/linked-issue.yml) | Yes, on pull requests |
| Device firmware `main()` | Zephyr application start | `firmware/health-ring/src/main/main.c` and the other three `firmware/<device>/src/main/main.c` sketches | No; the sketches do not build (missing headers) |
| Host unit tests | `ctest` over three CMake trees | [`devices/health-band-neuro/firmware/tests/CMakeLists.txt`](../../devices/health-band-neuro/firmware/tests/CMakeLists.txt), [`firmware/health-band-neuro/tests/CMakeLists.txt`](../../firmware/health-band-neuro/tests/CMakeLists.txt), [`firmware/shared/tests/CMakeLists.txt`](../../firmware/shared/tests/CMakeLists.txt) | Yes, in CI |
| Web server | `pnpm dev` or `pnpm start` | [`apps/web/server/_core/index.ts`](../../apps/web/server/_core/index.ts), scripts in [`apps/web/package.json`](../../apps/web/package.json) | Not verified in this repository's CI |
| Release script | Python CLI | [`firmware/build-system/eos_release.py`](../../firmware/build-system/eos_release.py) | Not run in CI; needs `NRF5_SDK_PATH` |
| L1 checks | Python CLI; `run_all_checks.py` overwrites `VERIFICATION_REPORT.md` | [`verification/run_all_checks.py`](../../verification/run_all_checks.py) | Manual only |
| L3 runner | Python CLI with `--sim` | [`prototype/test-runner/run_l3_verification.py`](../../prototype/test-runner/run_l3_verification.py) | Manual only, simulation mode |
| Simulation scenarios | Python CLI with `--scenario` and `--ci` | [`simulation/ebuild/eos_ebuild_full_sim.py`](../../simulation/ebuild/eos_ebuild_full_sim.py) | Manual only |
| Factory test | Python CLI with `--demo` | [`firmware/shared/factory-test/eos_factory_test.py`](../../firmware/shared/factory-test/eos_factory_test.py) | Demo mode only (committed demo report) |
| J-Link flashing | Shell script | [`prototype/bring-up/jlink/flash_all_devices.sh`](../../prototype/bring-up/jlink/flash_all_devices.sh) | Not used on hardware ([`README.md`](../../README.md)) |
| Clinical analysis | Python CLI with `--demo` | [`clinical/analysis/clinical_analysis_pipeline.py`](../../clinical/analysis/clinical_analysis_pipeline.py) | Demo data only |

## Main sequence diagrams

### CI host tests (current state)

```mermaid
sequenceDiagram
  participant Dev as "Contributor"
  participant GH as "GitHub Actions"
  participant HT as "host-tests matrix (3 trees)"
  participant ELF as "firmware-elf-gap"
  Dev->>GH: push or pull request
  GH->>HT: checkout (SHA-pinned), apt install cmake, ninja, gcc
  HT->>HT: cmake configure and build
  HT->>HT: ctest --no-tests=error --timeout 120
  HT->>HT: assert test count equals expected (4, 2, 1)
  HT->>HT: assert git status is clean
  GH->>ELF: configure with EOS_BUILD_FIRMWARE_ELF=ON
  ELF-->>GH: configure must fail and name the missing files
```

### Device firmware start (as written, not run on a device)

The order below is read from `main()` in `firmware/health-ring/src/main/main.c`; the other sketches follow the same pattern.

```mermaid
sequenceDiagram
  participant M as "main()"
  participant CR as "crash-recovery"
  participant PV as "provisioning"
  participant PW as "power"
  participant DB as "data-buffer"
  participant BL as "ble-stack"
  participant OT as "ota"
  M->>CR: crash_recovery_init()
  M->>PV: provisioning_load() and provisioning_apply()
  M->>PW: power_manager_init(callback)
  M->>DB: data_buffer_init()
  M->>BL: ble_manager_init(callback) and device services
  M->>OT: image state handling
  M->>CR: crash_register_thread(sensor, algorithm)
  Note over M: sensor and algorithm threads kick the watchdog in their loops
```

### Web app request and simulator stream (current state)

```mermaid
sequenceDiagram
  participant B as "Browser client"
  participant S as "Express server"
  participant O as "Manus OAuth"
  participant T as "tRPC /api/trpc"
  participant D as "MySQL"
  participant W as "Simulator /api/ws/simulate"
  B->>S: GET page
  B->>O: sign in
  O-->>S: /api/oauth/callback sets session
  B->>T: procedure call (for example devices.list)
  T->>D: query via Drizzle
  D-->>T: rows
  T-->>B: superjson result
  B->>W: open WebSocket
  W-->>B: health, ecg and status messages on timers
```

## Build, test and release flow through the allowlisted workflows

- **Today.** The repository has two workflow files, `firmware-test.yml` and `linked-issue.yml` ([`.github/workflows/`](../../.github/workflows)). Neither name is in the organisation allowlist (`ci.yml`, `pr-policy.yml`, `codeql.yml`, `scorecard.yml`, `scheduled.yml`, `release.yml`, `docs.yml`). Pull-request CI runs without the approval gate.
- **Tests not in CI.** Python unit tests in [`verification/`](../../verification), [`prototype/`](../../prototype), [`clinical/analysis/`](../../clinical/analysis), [`api/sdks/python/tests/`](../../api/sdks/python/tests), `apps/desktop-app/*/tests` and [`firmware/build-system/test_eos_release.py`](../../firmware/build-system/test_eos_release.py); Vitest specs in `apps/web/server/*.test.ts`; Zephyr ztest suites in `firmware/shared/*/tests`. None of these run in a workflow.
- **Release.** No tags and no GitHub releases exist (`git tag` and `gh release list` return nothing at c258468). The workflow triggers on `v*` tags but has no release job. Packaging and signing exist only in the local release script.
- **Target.** Move the host tests to `ci.yml` and the policy job to `pr-policy.yml`, behind the reusable-workflow-guard and approval gate ([#101](https://github.com/embeddedos-org/eos-health/issues/101), EI18); add the missing suites to `ci.yml`; any release goes through `release.yml` with checksums, SBOM and provenance and a signer outside the build identity (ADR-205; `architecture.md` §11, Beta row).

## Place in the end-to-end flow

The end-to-end flow names no stage owner role for eos-health. The table maps what the repository holds to the twelve stages.

| Stage | eos-health today | Design expectation |
| --- | --- | --- |
| 1 Intent and discovery | Device concepts, roadmaps and patent material in [`devices/`](../../devices) and [`roadmap/`](../../roadmap) | Journey A or B through ebuild or EoStudio (ADR-204) |
| 2 Engineering plan | `ebuild.config` files that no tool reads | EC01 envelope, plan and lock (ADR-202); G0 needs inventory entry, named owner, EI15 status and cleaned claims (EI16) |
| 3 Hardware design and validation | KiCad schematics for two devices in this repository | Hardware-owned V0 to V4 in ePhysicalAI-PCB-Hardware-Designs (ADR-206, EC03) |
| 4 Native build | Host builds only; device builds blocked | Native tools through ebuild adapters (EP4) |
| 5 Verification | 7 host unit tests in CI; manual Python checks; simulation-mode L3 | Typed receipts, simulation separate from hardware (ADR-208, EC06) |
| 6 Composition | None | Only if selected by embeddedos-stack after meeting the gate floor |
| 7 Release | None | `release.yml`, SBOM, provenance, independent reviewer and signer (ADR-205, EC07) |
| 8 Factory and provisioning | Factory test demo mode; provisioning module; J-Link script | Work order, fixture, operator and target identity through EC09 (ADR-205, zone Z4) |
| 9 Deploy | None | Device role D profile |
| 10 Operate | Simulated data in the web app | Local control authority and trust zones (ADR-207) |
| 11 Update and recovery | Repository-local OTA module and update package format | eFirmware and eBoot installation transaction (EC09, EC16) |
| 12 Feedback and change | Issues with linked-issue policy on pull requests | Issue, triage, ADR, revised plan |

## Current state

- The only automated execution is the CI workflow for host tests and the ELF-gap check, plus the linked-issue policy.
- Every other entry point is a manual script, and several run only in demo or simulation mode.
- No device firmware runs anywhere.

## Target state (v10.2.1)

- CI lanes in the allowlisted files only, with approval-gated pull-request CI (EI18).
- Required jobs cover every maintained test suite and never use `continue-on-error` or `|| true` (EI18 acceptance; `architecture.md` §11 Alpha row).
- A device change follows stages 2 to 5 and 7 with typed evidence; stages 8 to 11 use the eFirmware and eBoot contracts (EC09, EC16).

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| Workflow files are not in the organisation allowlist and pull-request CI is not approval-gated | [`.github/workflows/firmware-test.yml`](../../.github/workflows/firmware-test.yml), [`.github/workflows/linked-issue.yml`](../../.github/workflows/linked-issue.yml) | [#101](https://github.com/embeddedos-org/eos-health/issues/101); EI18 ([.github#58](https://github.com/embeddedos-org/.github/issues/58)) |
| Existing Python, Vitest and ztest suites are not run by any workflow, so they provide no automated evidence (the Alpha floor needs blocking host tests in CI) | Test files listed under "Tests not in CI" above; [`.github/workflows/firmware-test.yml`](../../.github/workflows/firmware-test.yml) runs only CMake trees | [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117) |
| No release lane: no `release.yml`, tags or GitHub releases; packaging and signing happen in a local script | [`firmware/build-system/eos_release.py`](../../firmware/build-system/eos_release.py); `git tag` empty; `gh release list` empty | [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117) |
| Programming paths are repository-local (J-Link script, factory test) rather than the EC09 programming contract with one programming owner | [`prototype/bring-up/jlink/flash_all_devices.sh`](../../prototype/bring-up/jlink/flash_all_devices.sh); [`firmware/shared/factory-test/eos_factory_test.py`](../../firmware/shared/factory-test/eos_factory_test.py) | [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117) |
| About 236 MiB of tracked files, mostly committed media and duplicated document packages, are in the repository (EI18 names eos-health for large-media removal) | `git ls-files` total about 241,600 KiB at c258468; largest file `docs/media/health-key-ultra/healthkey-ulta_marketing.mp4` (about 23 MB) | EI18 ([.github#58](https://github.com/embeddedos-org/.github/issues/58)) |
| Python packaging metadata generated by a local install is committed | `apps/desktop-app/health-band-neuro/src/healthband_desktop.egg-info/`, `apps/desktop-app/health-key-ultra/src/healthkey_desktop.egg-info/` | [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117) |
