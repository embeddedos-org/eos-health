# eos-health: Execution flow

- Status: Proposed
- Last verified against: main at c258468
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

## Entry points

| Entry point | Kind | Defined in | Runs today |
| --- | --- | --- | --- |
| `CI — eos-health` workflow (jobs `host-tests`, `firmware-elf-gap`) | CI, on push to `master`, `main`, `develop`, tags `v*`, and pull requests to `master` and `main` | [`.github/workflows/firmware-test.yml`](../../.github/workflows/firmware-test.yml) | Yes; run for c258468 concluded "success" on 2026-12-14 (GitHub Actions run list) |
| `Linked issue policy` workflow | CI, on pull request `opened`, `edited`, `reopened`, `synchronize` | [`.github/workflows/linked-issue.yml`](../../.github/workflows/linked-issue.yml) | Yes, on pull requests |
| Device firmware `main()` | Zephyr application start | `firmware/health-ring/src/main/main.c` and the other three `firmware/<device>/src/main/main.c` sketches | No; the sketches do not build (missing headers) |
| TENS session | Zephyr thread `tens_thread_fn` waiting on `tens_msgq` | [`firmware/health-band-neuro/src/main/main.c`](../../firmware/health-band-neuro/src/main/main.c), [`firmware/health-band-neuro/algorithms/tens_controller.c`](../../firmware/health-band-neuro/algorithms/tens_controller.c) | No (not buildable, never run on hardware) |
| Host unit tests | `ctest` over three CMake trees | [`devices/health-band-neuro/firmware/tests/CMakeLists.txt`](../../devices/health-band-neuro/firmware/tests/CMakeLists.txt), [`firmware/health-band-neuro/tests/CMakeLists.txt`](../../firmware/health-band-neuro/tests/CMakeLists.txt), [`firmware/shared/tests/CMakeLists.txt`](../../firmware/shared/tests/CMakeLists.txt) | Yes, in CI |
| Zephyr ztest suites | `west build -b native_sim` | [`firmware/shared/data-buffer/tests/`](../../firmware/shared/data-buffer/tests), [`firmware/shared/provisioning/tests/`](../../firmware/shared/provisioning/tests); setup in [`docs/CONTRIBUTING-zephyr.md`](../CONTRIBUTING-zephyr.md) | Manual only |
| Web server | `pnpm dev` (`tsx watch server/_core/index.ts`) or `pnpm build` then `pnpm start` | [`apps/web/server/_core/index.ts`](../../apps/web/server/_core/index.ts), scripts in [`apps/web/package.json`](../../apps/web/package.json) | Not verified in this repository's CI |
| Web tests and type check | `pnpm test` (`vitest run`), `pnpm check` (`tsc --noEmit`), `pnpm db:push` (Drizzle generate and migrate) | [`apps/web/package.json`](../../apps/web/package.json) | Not in CI at c258468 |
| Release script | Python CLI | [`firmware/build-system/eos_release.py`](../../firmware/build-system/eos_release.py) | Not run in CI; needs `NRF5_SDK_PATH` |
| L1 checks | Python CLI; `run_all_checks.py` overwrites `VERIFICATION_REPORT.md` | [`verification/run_all_checks.py`](../../verification/run_all_checks.py) | Manual only |
| L2 simulations | Python CLI | [`verification/run_l2_verification.py`](../../verification/run_l2_verification.py), [`simulation/ebuild/eos_ebuild_full_sim.py`](../../simulation/ebuild/eos_ebuild_full_sim.py) (`--scenario`, `--ci`) | Manual only |
| L3 runner | Python CLI with `--sim` (default), `--device`, `--suite`, `--report` | [`prototype/test-runner/run_l3_verification.py`](../../prototype/test-runner/run_l3_verification.py) | Manual only, simulation mode |
| Bring-up, calibration, environmental, BLE hardware test | Python CLIs | [`prototype/hardware-l3/`](../../prototype/hardware-l3) (argument lists in [COMPONENT-DESIGN.md](COMPONENT-DESIGN.md#28-prototype-and-l3-tooling)) | Not used on hardware ([`README.md`](../../README.md)) |
| Factory test | Python CLI with `--demo` | [`firmware/shared/factory-test/eos_factory_test.py`](../../firmware/shared/factory-test/eos_factory_test.py) | Demo mode only (committed demo report) |
| J-Link flashing | Shell script | [`prototype/bring-up/jlink/flash_all_devices.sh`](../../prototype/bring-up/jlink/flash_all_devices.sh) | Not used on hardware ([`README.md`](../../README.md)) |
| Clinical analysis | Python CLI with `--demo` | [`clinical/analysis/clinical_analysis_pipeline.py`](../../clinical/analysis/clinical_analysis_pipeline.py) | Demo data only |
| Python unit tests | `python -m pytest` or `unittest` per directory | `test_*.py` files listed in [COMPONENT-DESIGN.md](COMPONENT-DESIGN.md#subsystem-detail) | Not in CI at c258468 |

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
  GH->>ELF: install gcc-arm-none-eabi, configure with EOS_BUILD_FIRMWARE_ELF=ON
  ELF-->>GH: configure must fail and log "required files do not exist"
```

### Device firmware start (as written, not run on a device)

The order below is read from `main()` in `firmware/health-ring/src/main/main.c`; the other sketches follow the same pattern (HEALTH-KEY ULTRA adds `usb_enable(usb_status_cb)` before BLE).

```mermaid
sequenceDiagram
  participant M as "main()"
  participant CR as "crash-recovery"
  participant PV as "provisioning"
  participant PW as "power"
  participant DB as "data-buffer"
  participant BL as "ble-stack"
  participant OT as "ota"
  M->>CR: crash_recovery_init() (watchdog, crash log, safe boot after 3 crash boots)
  M->>PV: provisioning_load() and provisioning_apply()
  M->>PW: power_manager_init(callback)
  M->>DB: data_buffer_init()
  M->>BL: ble_manager_init(callback)
  M->>OT: ota_confirm_image() (MCUboot confirm)
  M->>CR: crash_register_thread(sensor 2000 ms, algorithm 60000 ms)
  Note over M: K_THREAD_DEFINE threads kick the watchdog in their loops
```

### TENS session (as written, not run on a device)

```mermaid
sequenceDiagram
  participant BLE as "Band BLE service (absent)"
  participant Q as "tens_msgq"
  participant T as "tens_thread_fn"
  participant C as "tens_run_session"
  participant HW as "band_sensors_tens_* (absent)"
  BLE->>Q: tens_command_t
  Q->>T: k_msgq_get (blocking)
  T->>T: reject if intensity over 80 mA or duration over 1800 s
  T->>C: run session
  C->>HW: measure electrode impedance (500 to 5000 ohm)
  C->>C: limit charge per phase, ramp up in 20 steps
  loop until duration ends or TENS_MODE_STOP arrives
    C->>HW: biphasic pulse pair
    C->>Q: k_msgq_get (non-blocking) for stop
  end
  C->>HW: ramp down, H-bridge off, current 0
```

### Prototype bring-up (as written, not run on hardware)

```mermaid
sequenceDiagram
  participant Op as "Operator"
  participant B as "eos_bringup.py"
  participant J as "J-Link (pylink)"
  participant D as "Device under test"
  Op->>B: --device --unit --jlink-sn
  B->>Op: step_visual_inspection, step_power_on_check
  B->>J: step_jlink_connect (SWD)
  B->>J: step_flash_firmware
  J->>D: program image
  B->>D: step_post_flash_test, step_provisioning
  B->>D: step_factory_sensor_test
  B->>B: step_final_qc, write result JSON and QR label
  Note over B,J: without pylink the step records a manual procedure instead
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
  W-->>B: health 1 s, ecg 50 ms, status 5 s
  B->>W: setTENS or triggerBreathTest (simulated state only)
```

## Build, test and release flow through the allowlisted workflows

| Workflow and job | Steps | Pass condition |
| --- | --- | --- |
| `firmware-test.yml` `host-tests` (matrix: devices tree 4, firmware tree 2, shared constants 1) | checkout; `apt-get install cmake ninja-build gcc g++`; `cmake -S <source> -B build -G Ninja`; `cmake --build`; `ctest --no-tests=error --timeout 120 --output-on-failure`; count check; `git status --porcelain` check | All tests pass, test count equals `expected_tests`, working tree unchanged |
| `firmware-test.yml` `firmware-elf-gap` | checkout; `apt-get install cmake gcc-arm-none-eabi binutils-arm-none-eabi`; configure `devices/health-band-neuro/firmware` with `-DEOS_BUILD_FIRMWARE_ELF=ON` | Configure fails and the log contains "required files do not exist" (inverted check) |
| `linked-issue.yml` `policy` | Calls `embeddedos-org/.github/.github/workflows/linked-issue-policy.yml@9c70a24…` with read-only permissions | The pull request closes a linked issue |

- **Allowlist.** The repository has two workflow files, `firmware-test.yml` and `linked-issue.yml` ([`.github/workflows/`](../../.github/workflows)). Neither name is in the organisation allowlist (`ci.yml`, `pr-policy.yml`, `codeql.yml`, `scorecard.yml`, `scheduled.yml`, `release.yml`, `docs.yml`). Pull-request CI runs without the approval gate ([#101](https://github.com/embeddedos-org/eos-health/issues/101); fork runs awaiting approval: [#124](https://github.com/embeddedos-org/eos-health/issues/124)).
- **Tests not in CI at c258468.** Python unit tests in [`verification/`](../../verification), [`prototype/`](../../prototype), [`clinical/analysis/`](../../clinical/analysis), [`api/sdks/python/tests/`](../../api/sdks/python/tests), `apps/desktop-app/*/tests`, [`apps/web/healthkey/test_vitals.py`](../../apps/web/healthkey/test_vitals.py) and [`firmware/build-system/test_eos_release.py`](../../firmware/build-system/test_eos_release.py); Vitest specs in `apps/web/server/*.test.ts`; Zephyr ztest suites in `firmware/shared/*/tests`. Issue [#115](https://github.com/embeddedos-org/eos-health/issues/115) was closed on 2026-12-16 by a commit after c258468 that adds Python and web suites to CI; this set does not describe that later commit.
- **Release.** No tags and no GitHub releases exist (`git tag` and `gh release list` return nothing at c258468). The workflow triggers on `v*` tags but has no release job. Packaging and signing exist only in the local release script.
- **Target.** Move the host tests to `ci.yml` and the policy job to `pr-policy.yml`, behind the reusable-workflow-guard and approval gate ([#101](https://github.com/embeddedos-org/eos-health/issues/101), EI18); add the missing suites to `ci.yml` with typed results (EI28); any release goes through one tag-triggered `release.yml` with checksums, SBOM, provenance and an EC07 manifest and a signer outside the build identity (EI27; ADR-205; `architecture.md` §11, Beta row).

## Place in the organisation flow diagrams

### Build DAG (diagram 05)

`diagrams/05-build-dag.mmd` has the nodes RES (resolve project, target and lock), HSI (pinned HSI and board bindings), ENV (pinned host, tools and SDK), FW (firmware native build), ML (model build, optional), HGG and CAD (verified V0 to V4 bundle and approved hardware exports), VERIFY (declared test suites and artifact manifests), REL (candidate, SBOM, provenance), APPROVE and LOCK.

| Diagram 05 node | eos-health today | Status |
| --- | --- | --- |
| RES | No project envelope or lock; `ebuild.config` read by no tool | Not implemented |
| HSI | No board bindings; board facts are prose and two KiCad schematics | Not implemented (ADR-206, EI34) |
| ENV | SDK by path (`NRF5_SDK_PATH`), Zephyr version not pinned, no `west.yml` | Partial |
| FW | `firmware/build-system/CMakeLists.txt` and the guarded ELF in `devices/health-band-neuro/firmware/CMakeLists.txt`; neither builds | Not implemented |
| ML | `tflite_run_inference` hook only | Not implemented |
| HGG, CAD | Schematics have no V0 to V4 receipts and no hardware-repository bundle | Not implemented (EC03) |
| VERIFY | CI host tests with pinned counts (7 tests); other suites manual | Partial |
| REL, APPROVE, LOCK | Local `eos_release.py`; no release lane, reviewer or signer | Not implemented |

```mermaid
flowchart LR
  RES["RES: no envelope or lock"] -.-> ENV["ENV: SDK path, Zephyr unpinned"]
  RES -.-> HSI["HSI: none"]
  ENV --> FW["FW: nRF5 CMake and guarded ELF (do not build)"]
  HSI -.-> FW
  FW -.-> VERIFY["VERIFY: 7 host tests in CI"]
  VERIFY -.-> REL["REL: local eos_release.py only"]
  REL -.-> APPROVE["APPROVE: none"]
```

### Update and feedback loop (diagram 07)

| Diagram 07 node | eos-health today | Status |
| --- | --- | --- |
| INC (observed incident or new requirement) | GitHub issues raised against the scripts and documents (for example [#99](https://github.com/embeddedos-org/eos-health/issues/99)) | Partial: no field incidents (no device in use) |
| ISSUE (triage, issue, org ADR, change impact) | Issues and linked-issue policy; no repository-local ADR; [`MEMORY.md`](../../MEMORY.md) decision table empty | Partial |
| PLAN | None | Not implemented |
| TEST (build, affected tests, evidence in allowlisted workflows) | `firmware-test.yml` (not allowlisted) | Partial |
| APPROVE (approving review and release signature) | Pull request review; no release signature | Partial |
| STAGE, COMP (authenticated distribution, compatibility, authority, maintenance mode) | Planned OTA over BLE; `min-battery-pct` and `rollback-on-failure` manifest metadata | Not implemented |
| TRIAL, COMMIT, REC | MCUboot test upgrade and `ota_confirm_image`; safe boot after three crash boots | Partial, not run |

### Qualification lanes (diagram 08)

The repository sits before E0 (G0: inventory, contracts, ownership, EI15 security track, EI16 claims). G0 needs a named owner (OD-7; no `CODEOWNERS`), cleaned claims (EI16), an EI15 admission status and contract rows (EI29). E1 (G1 to G2, real device, boot, storage and control) needs a physical board, which does not exist. The EB:B lanes (B0 to B4) do not apply until the firmware is built through ebuild. Domain-package expansion is G9 (register V1029, roadmap T24) and additionally needs the health intended-use gates HC0 to HC4.

## Place in the end-to-end flow

The end-to-end flow names no stage owner role for eos-health, and its finding 29 records that domain packages are outside the flow (EI31). The table maps what the repository holds to the twelve stages.

| Stage | eos-health today | Design expectation |
| --- | --- | --- |
| 1 Intent and discovery | Device concepts, roadmaps and patent material in [`devices/`](../../devices) and [`roadmap/`](../../roadmap) | Journey A or B through ebuild or EoStudio (ADR-204) |
| 2 Engineering plan | `ebuild.config` files that no tool reads | EC01 envelope, plan and lock (ADR-202); G0 needs inventory entry, named owner, EI15 status and cleaned claims (EI16) |
| 3 Hardware design and validation | KiCad schematics for two devices in this repository | Hardware-owned V0 to V4 in ePhysicalAI-PCB-Hardware-Designs (ADR-206, EC03) |
| 4 Native build | Host builds only; device builds blocked | Native tools through ebuild adapters (EP4) |
| 5 Verification | 7 host unit tests in CI; manual Python checks; simulation-mode L3 | Typed receipts, simulation separate from hardware (ADR-208, EC06) |
| 6 Composition | None | Only if selected by embeddedos-stack after meeting the gate floor; release scope open (EI31, ADR-204) |
| 7 Release | None | `release.yml`, SBOM, provenance, independent reviewer and signer (ADR-205, EC07, EI27) |
| 8 Factory and provisioning | Factory test demo mode; provisioning module; bring-up and calibration scripts; J-Link script | Work order, fixture, operator and target identity through EC09 (ADR-205, zone Z4); enrolment through eSec (flow F27) |
| 9 Deploy | None | Device role D profile |
| 10 Operate | Simulated data in the web app | Local control authority and trust zones (ADR-207) |
| 11 Update and recovery | Repository-local OTA module over MCUboot and update package format | eFirmware and eBoot installation transaction (EC09, EC16) |
| 12 Feedback and change | Issues with linked-issue policy on pull requests | Issue, triage, ADR, revised plan |

## Current state

- The only automated execution is the CI workflow for host tests and the ELF-gap check, plus the linked-issue policy.
- Every other entry point is a manual script, and several run only in demo or simulation mode or fall back to simulation when a hardware library is missing.
- No device firmware runs anywhere; the TENS session code has not run.

## Target state (v10.2.1)

- CI lanes in the allowlisted files only, with approval-gated pull-request CI (EI18).
- Required jobs cover every maintained test suite, emit typed results and never use `continue-on-error` or `|| true` (EI18 and EI28 acceptance; `architecture.md` §11 Alpha row).
- A device change follows stages 2 to 5 and 7 with typed evidence; stages 8 to 11 use the eFirmware and eBoot contracts (EC09, EC16).
- The domain package has a stated place in the end-to-end flow and a release scope (EI31).

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| Workflow files are not in the organisation allowlist and pull-request CI is not approval-gated | [`.github/workflows/firmware-test.yml`](../../.github/workflows/firmware-test.yml), [`.github/workflows/linked-issue.yml`](../../.github/workflows/linked-issue.yml) | [#101](https://github.com/embeddedos-org/eos-health/issues/101); [#124](https://github.com/embeddedos-org/eos-health/issues/124); EI18 ([.github#58](https://github.com/embeddedos-org/.github/issues/58)) |
| Existing Python, Vitest and ztest suites are not run by any workflow at c258468, so they provide no automated evidence (the Alpha floor needs blocking host tests in CI) | Test files listed under "Tests not in CI" above; [`.github/workflows/firmware-test.yml`](../../.github/workflows/firmware-test.yml) runs only CMake trees | [#115](https://github.com/embeddedos-org/eos-health/issues/115) (closed after c258468; re-verify at the next refresh); ztest: [#124](https://github.com/embeddedos-org/eos-health/issues/124); EI28 |
| No release lane: no `release.yml`, tags or GitHub releases; packaging and signing happen in a local script | [`firmware/build-system/eos_release.py`](../../firmware/build-system/eos_release.py); `git tag` empty; `gh release list` empty | [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117); EI27 ([.github#60](https://github.com/embeddedos-org/.github/issues/60)) |
| Programming paths are repository-local (J-Link script, factory test) rather than the EC09 programming contract with one programming owner | [`prototype/bring-up/jlink/flash_all_devices.sh`](../../prototype/bring-up/jlink/flash_all_devices.sh); [`firmware/shared/factory-test/eos_factory_test.py`](../../firmware/shared/factory-test/eos_factory_test.py) | [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117) |
| About 236 MiB of tracked files, mostly committed media and duplicated document packages, are in the repository (EI18 names eos-health for large-media removal) | `git ls-files` total about 241,600 KiB at c258468; largest directories `docs/images`, `devices/health-band-neuro`, `patent/health-band-neuro`, `docs/media`; largest file `docs/media/health-key-ultra/healthkey-ulta_marketing.mp4` (about 23 MB) | EI18 ([.github#58](https://github.com/embeddedos-org/.github/issues/58)) |
| Python packaging metadata generated by a local install is committed | `apps/desktop-app/health-band-neuro/src/healthband_desktop.egg-info/`, `apps/desktop-app/health-key-ultra/src/healthkey_desktop.egg-info/` | [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117) |
| The domain package has no place in the build DAG, update loop or end-to-end stages | Diagram 05, 07 and 08 tables above; end-to-end flow finding 29 | EI31 ([eos-health#114](https://github.com/embeddedos-org/eos-health/issues/114)) |
