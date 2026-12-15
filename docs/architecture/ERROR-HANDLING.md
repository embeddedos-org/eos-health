# eos-health: Error handling

- Status: Proposed
- Last verified against: main at c258468
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

## Error model and codes

| Layer | Model | Defined in |
| --- | --- | --- |
| Shared firmware modules | `int` return, `0` on success and negative Zephyr errno values on failure (`-EINVAL`, `-ENOBUFS`, `-EAGAIN`, `-EBUSY`, `-EBADMSG`, `-EACCES`, `-ENODEV`, `-ENODATA`) | [`firmware/shared/data-buffer/data_buffer.c`](../../firmware/shared/data-buffer/data_buffer.c), [`firmware/shared/ota/ota_manager.c`](../../firmware/shared/ota/ota_manager.c), [`firmware/shared/provisioning/provisioning.c`](../../firmware/shared/provisioning/provisioning.c), [`firmware/shared/power/power_manager.c`](../../firmware/shared/power/power_manager.c), [`firmware/shared/crash-recovery/crash_recovery.c`](../../firmware/shared/crash-recovery/crash_recovery.c) |
| OTA status reported over BLE | `OTA_STATUS_ERROR` (`0xFF`) with error codes `OTA_ERR_CRC`, `OTA_ERR_HASH`, `OTA_ERR_SIGNATURE`, `OTA_ERR_FLASH`, `OTA_ERR_BOOT`, `OTA_ERR_BATTERY`; state machine `ota_state_t` with `OTA_STATE_ERROR` and `OTA_STATE_ROLLBACK` | [`firmware/shared/ota/ota_manager.h`](../../firmware/shared/ota/ota_manager.h) |
| Fault classification | `crash_type_t`: watchdog, hard, bus, usage and memory faults, stuck thread, stack overflow, assert; record with PC, LR, SP and uptime | [`firmware/shared/crash-recovery/crash_recovery.h`](../../firmware/shared/crash-recovery/crash_recovery.h) |
| Web server | `TRPCError` with `UNAUTHORIZED` and `FORBIDDEN` from the procedure middleware | [`apps/web/server/_core/trpc.ts`](../../apps/web/server/_core/trpc.ts) |
| Python SDK | Exception hierarchy `EosHealthError` with `AuthenticationError` (401), `InsufficientScopeError` (403), `DeviceNotFoundError` (404), `RateLimitError` (429) and `DeviceCapabilityError` | [`api/sdks/python/eos_health/exceptions.py`](../../api/sdks/python/eos_health/exceptions.py), [`api/sdks/python/eos_health/client.py`](../../api/sdks/python/eos_health/client.py) |
| JavaScript SDK | `EosHealthError` with `AuthenticationError`, `RateLimitError`, `DeviceNotFoundError` and `InsufficientScopeError` | [`api/sdks/javascript/src/errors.ts`](../../api/sdks/javascript/src/errors.ts) |
| Engineering scripts | Process exit status; `run_all_checks.py` returns `0` only when every check passes | [`verification/run_all_checks.py`](../../verification/run_all_checks.py) |
| Release script | Functions return `None` and print `[ERROR]` on configure, build, missing binary or image-too-large-for-slot failures | [`firmware/build-system/eos_release.py`](../../firmware/build-system/eos_release.py) |

No code in the repository uses namespaced status codes in the sense of EC17.

## Timeouts and retries

| Where | Behaviour | Defined in |
| --- | --- | --- |
| CI tests | `ctest --timeout 120`: a hung test fails by name | [`.github/workflows/firmware-test.yml`](../../.github/workflows/firmware-test.yml) |
| L3 runner suites | Per-suite timeout (60 or 120 seconds); `TimeoutExpired` records the suite as not passed with summary "Timed out" | [`prototype/test-runner/run_l3_verification.py`](../../prototype/test-runner/run_l3_verification.py) |
| Data buffer sync | Sync callback returns `-EAGAIN` when BLE is congested, which pauses the sync | [`firmware/shared/data-buffer/data_buffer.h`](../../firmware/shared/data-buffer/data_buffer.h) |
| OTA transfer | `ble_notify_ota_retransmit(offset)` asks the peer to resend from an offset | [`firmware/shared/ble-stack/ble_manager.h`](../../firmware/shared/ble-stack/ble_manager.h) |
| Thread watchdog | Threads register a timeout with `crash_register_thread` and call `crash_thread_kick` in their loops | [`firmware/shared/crash-recovery/crash_recovery.h`](../../firmware/shared/crash-recovery/crash_recovery.h), `firmware/health-ring/src/main/main.c` |
| Python SDK | Request timeout parameter, default 30 seconds | [`api/sdks/python/eos_health/client.py`](../../api/sdks/python/eos_health/client.py) |

## Pass, fail and not run

The repository's own rule file defines four states, `PASS`, `FAIL`, `NOT RUN` and `UNKNOWN`, and says a suite that skipped every relevant test is not a pass ([`VERIFY.md`](../../VERIFY.md)). ADR-208 adds that a timeout or a stub is never a pass, and that simulation is never hardware evidence.

```mermaid
flowchart TD
  RUN["Check executed?"] -->|"no"| NR["NOT RUN"]
  RUN -->|"yes"| COMP["Completed within timeout?"]
  COMP -->|"no: timeout or crash"| FAIL["FAIL (never PASS, ADR-208)"]
  COMP -->|"yes"| CNT["Expected tests ran (count pinned, none skipped)?"]
  CNT -->|"no"| FAIL
  CNT -->|"yes"| EXIT["Exit status zero and output read?"]
  EXIT -->|"no"| FAIL
  EXIT -->|"yes"| DIM["Which evidence dimension?"]
  DIM -->|"host test"| PASSH["PASS (host test only)"]
  DIM -->|"simulation or demo mode"| PASSS["PASS (simulation only, not hardware)"]
  DIM -->|"hardware on exact target"| PASSHW["PASS (hardware), none recorded today"]
```

How the existing checks map to this:

| Check | Current behaviour | Matches the rule? |
| --- | --- | --- |
| CI host tests | `--no-tests=error`, pinned test counts, `--timeout 120`, clean-tree assertion, `fail-fast: false` ([`.github/workflows/firmware-test.yml`](../../.github/workflows/firmware-test.yml)) | Yes, for the host-test dimension |
| CI `firmware-elf-gap` | Inverted check: success means the ELF still refuses to configure and names the missing files | Yes; it records a known gap and is not a firmware build pass |
| Host test trees with absent modules | Suites whose module source is absent are skipped at configure time with a warning; the CI count pin turns a drop into a failure ([`firmware/health-band-neuro/tests/CMakeLists.txt`](../../firmware/health-band-neuro/tests/CMakeLists.txt)) | Yes, while the count pin stays |
| L3 runner | Timeouts and exceptions are recorded as not passed; simulated OTA test cases have fixed passing outcomes and the report summarises all suites as passed in "HIL Simulation" mode ([`L3_VERIFICATION_REPORT.md`](../../L3_VERIFICATION_REPORT.md)) | Partly: timeouts are handled; simulated results are not kept apart from hardware results |
| Factory test, clinical analysis | `--demo` modes produce reports from synthetic data | Not hardware or clinical evidence; outputs must be labelled demo |

## Recovery and rollback

- **Firmware image.** The OTA manager has a rollback state, and the update manifest written by the release script carries `"rollback-on-failure": true` and `"min-battery-pct": 20` metadata ([`firmware/shared/ota/ota_manager.h`](../../firmware/shared/ota/ota_manager.h), [`firmware/build-system/eos_release.py`](../../firmware/build-system/eos_release.py)). None of this has run on a device.
- **Faults.** Crash recovery records the fault and can enter a safe-boot mode with dedicated BLE advertising (`crash_enter_safe_boot`, `ble_start_safe_boot_advertising` in [`firmware/shared/crash-recovery/crash_recovery.h`](../../firmware/shared/crash-recovery/crash_recovery.h)).
- **Data.** Sensor records persist in a flash ring buffer with an overflow flag, so records survive a reset ([`firmware/shared/data-buffer/data_buffer.h`](../../firmware/shared/data-buffer/data_buffer.h)); not verified on a device.
- **Repository state.** `run_all_checks.py` overwrites `VERIFICATION_REPORT.md`; recovery is through version control ([`README.md`](../../README.md), "L1 verification scripts").

## Logging

- Firmware modules use Zephyr logging (`LOG_MODULE_REGISTER`, `LOG_ERR`), for example in [`firmware/shared/data-buffer/data_buffer.c`](../../firmware/shared/data-buffer/data_buffer.c).
- The web server logs to the console ([`apps/web/server/_core/index.ts`](../../apps/web/server/_core/index.ts), [`apps/web/server/simulation.ts`](../../apps/web/server/simulation.ts)).
- Python tools print coloured status lines and write Markdown or JSON reports.
- CI output is in GitHub Actions logs; no artifact is uploaded.

## Current state

- Firmware error handling follows Zephyr errno conventions and has not run on a device.
- CI already enforces the most important ADR-208 rules for host tests: zero tests is an error, a timeout is a failure and a dropped test count is a failure.
- Manual tools mix simulated and real-hardware semantics in one pass or fail result.

## Target state (v10.2.1)

- Runtime status and error codes are stable and namespaced, with unknown-code handling and retryability (EC17; home is open decision OD-4).
- Every test result is a typed EC06 receipt: pass, fail, blocked, not run, unsupported or cancelled; expected versus unexpected timeout; required versus advisory (ADR-208 decision 2).
- Update recovery follows the eBoot and eFirmware installation transaction: compatibility, rollback floor, trial boot against required function health, then confirm or recover (end-to-end stage 11; EC09).

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| L3 and demo-mode tools do not separate simulated outcomes from hardware outcomes in their pass or fail results | [`prototype/test-runner/run_l3_verification.py`](../../prototype/test-runner/run_l3_verification.py); [`firmware/shared/factory-test/eos_factory_test.py`](../../firmware/shared/factory-test/eos_factory_test.py) `--demo` | [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117) |
| No namespaced status and error codes; firmware, web and SDK each use their own scheme | Error model table above; EC17 row in the contract index | [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117) |
| Update recovery is designed locally instead of through the eBoot and eFirmware installation transaction | [`firmware/shared/ota/ota_manager.h`](../../firmware/shared/ota/ota_manager.h); [`firmware/build-system/eos_release.py`](../../firmware/build-system/eos_release.py) manifest metadata | [eos-health#106](https://github.com/embeddedos-org/eos-health/issues/106) |
