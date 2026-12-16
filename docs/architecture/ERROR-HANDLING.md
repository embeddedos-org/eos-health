# eos-health: Error handling

- Status: Proposed
- Last verified against: main at c258468
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

## Error model and codes

| Layer | Model | Defined in |
| --- | --- | --- |
| Shared firmware modules | `int` return, `0` on success and negative Zephyr errno values on failure (`-EINVAL`, `-ENOBUFS`, `-EAGAIN`, `-EBUSY`, `-EBADMSG`, `-EACCES`, `-ENODEV`, `-ENODATA`) | [`firmware/shared/data-buffer/data_buffer.c`](../../firmware/shared/data-buffer/data_buffer.c), [`firmware/shared/ota/ota_manager.c`](../../firmware/shared/ota/ota_manager.c), [`firmware/shared/provisioning/provisioning.c`](../../firmware/shared/provisioning/provisioning.c), [`firmware/shared/power/power_manager.c`](../../firmware/shared/power/power_manager.c), [`firmware/shared/crash-recovery/crash_recovery.c`](../../firmware/shared/crash-recovery/crash_recovery.c) |
| HEALTH-BAND Neuro DSP | `hbn_result_t`: `HBN_OK` 0, `HBN_ERR_INIT` -1, `HBN_ERR_TIMEOUT` -2, `HBN_ERR_OVERFLOW` -3, `HBN_ERR_UNDERFLOW` -4, `HBN_ERR_CHECKSUM` -5, `HBN_ERR_INVALID` -6, `HBN_ERR_BUSY` -7, `HBN_ERR_NOT_READY` -8, `HBN_ERR_CALIBRATION` -9 | [`devices/health-band-neuro/firmware/include/health_band.h`](../../devices/health-band-neuro/firmware/include/health_band.h) |
| OTA status reported over BLE | `OTA_STATUS_STARTED` `0x01`, `OTA_STATUS_PROGRESS` `0x02`, `OTA_STATUS_COMPLETE` `0x03`, `OTA_STATUS_ERROR` `0xFF`; error codes `OTA_ERR_CRC` 1, `OTA_ERR_HASH` 2, `OTA_ERR_SIGNATURE` 3, `OTA_ERR_FLASH` 4, `OTA_ERR_BOOT` 5, `OTA_ERR_BATTERY` 6; state machine `ota_state_t` with `OTA_STATE_ERROR` and `OTA_STATE_ROLLBACK` | [`firmware/shared/ota/ota_manager.h`](../../firmware/shared/ota/ota_manager.h) |
| Fault classification | `crash_type_t`: watchdog 0, hard fault 1, bus fault 2, usage fault 3, memory fault 4, stuck thread 5, stack overflow 6, assert 7; record with PC, LR, SP and uptime | [`firmware/shared/crash-recovery/crash_recovery.h`](../../firmware/shared/crash-recovery/crash_recovery.h) |
| Power events | `POWER_EVENT_BATTERY_LOW` (below 20 %), `POWER_EVENT_BATTERY_CRITICAL` (below 5 %), `POWER_EVENT_THERMAL_THROTTLE`, charging start and complete, state change | [`firmware/shared/power/power_manager.h`](../../firmware/shared/power/power_manager.h) |
| BLE state | `BLE_STATE_SAFE_BOOT` and safe-boot advertising after repeated crashes | [`firmware/shared/ble-stack/ble_manager.h`](../../firmware/shared/ble-stack/ble_manager.h) |
| TENS controller | No return code: a rejected command is logged with `LOG_ERR` ("intensity too high", "duration too long", "electrode check failed") and the session is not started; charge-limit reduction is logged with `LOG_WRN` | [`firmware/health-band-neuro/src/main/main.c`](../../firmware/health-band-neuro/src/main/main.c), [`firmware/health-band-neuro/algorithms/tens_controller.c`](../../firmware/health-band-neuro/algorithms/tens_controller.c) |
| Web server | `TRPCError` with `UNAUTHORIZED` and `FORBIDDEN` from the procedure middleware; `HttpError(statusCode, message)` with `BadRequestError` 400, `UnauthorizedError` 401, `ForbiddenError` 403, `NotFoundError` 404 | [`apps/web/server/_core/trpc.ts`](../../apps/web/server/_core/trpc.ts), [`apps/web/shared/_core/errors.ts`](../../apps/web/shared/_core/errors.ts) |
| Python SDK | Exception hierarchy `EosHealthError` with `AuthenticationError` (401), `InsufficientScopeError` (403), `DeviceNotFoundError` (404), `RateLimitError` (429) and `DeviceCapabilityError` | [`api/sdks/python/eos_health/exceptions.py`](../../api/sdks/python/eos_health/exceptions.py), [`api/sdks/python/eos_health/client.py`](../../api/sdks/python/eos_health/client.py) |
| JavaScript SDK | `EosHealthError` with `AuthenticationError`, `RateLimitError`, `DeviceNotFoundError` and `InsufficientScopeError` | [`api/sdks/javascript/src/errors.ts`](../../api/sdks/javascript/src/errors.ts) |
| Engineering scripts | Process exit status: `0` when every check passed, `1` otherwise (`run_all_checks.py`, `check_firmware_syntax.py`, `validate_hardware.py`, `static_analysis.py`, `run_l3_verification.py`, `eos_bringup.py`, `factory_calibration.py`, `sensor_validation_suite.py`, `eos_factory_test.py`); `eos_factory_test.py` exits `2` when the device is not found in the BLE scan; `eos_ebuild_full_sim.py` exits `1` on a failed scenario only with `--ci` | [`verification/run_all_checks.py`](../../verification/run_all_checks.py), [`prototype/test-runner/run_l3_verification.py`](../../prototype/test-runner/run_l3_verification.py), [`firmware/shared/factory-test/eos_factory_test.py`](../../firmware/shared/factory-test/eos_factory_test.py), [`simulation/ebuild/eos_ebuild_full_sim.py`](../../simulation/ebuild/eos_ebuild_full_sim.py) |
| Release script | Functions return `None` and print `[ERROR]` on configure, build, missing binary or image-too-large-for-slot failures; the process exits `1` when no package was produced | [`firmware/build-system/eos_release.py`](../../firmware/build-system/eos_release.py) |

No code in the repository uses namespaced status codes in the sense of EC17; each layer has its own scheme.

## Timeouts and retries

| Where | Behaviour | Defined in |
| --- | --- | --- |
| CI tests | `ctest --timeout 120`: a hung test fails by name | [`.github/workflows/firmware-test.yml`](../../.github/workflows/firmware-test.yml) |
| L3 runner suites | Per-suite timeout (60 or 120 seconds); `TimeoutExpired` records the suite as not passed with summary "Timed out" | [`prototype/test-runner/run_l3_verification.py`](../../prototype/test-runner/run_l3_verification.py) |
| Data buffer sync | Sync callback returns `-EAGAIN` when BLE is congested, which pauses the sync | [`firmware/shared/data-buffer/data_buffer.h`](../../firmware/shared/data-buffer/data_buffer.h) |
| BLE reconnect | Delayable work item re-advertises after a disconnect or a failed connection | `reconnect_work_fn`, `ble_schedule_reconnect` in [`firmware/shared/ble-stack/ble_manager.c`](../../firmware/shared/ble-stack/ble_manager.c) |
| OTA transfer | `ble_notify_ota_retransmit(offset)` asks the peer to resend from an offset | [`firmware/shared/ble-stack/ble_manager.h`](../../firmware/shared/ble-stack/ble_manager.h) |
| Thread watchdog | Threads register a timeout with `crash_register_thread` and call `crash_thread_kick`; timeouts in the sketches range from 500 ms (EDA) to 600000 ms (HEALTH-LAB biosensor); the hardware watchdog resets the SoC | [`firmware/shared/crash-recovery/crash_recovery.c`](../../firmware/shared/crash-recovery/crash_recovery.c), `firmware/*/src/main/main.c` |
| TENS session | Session ends at `duration_s` or on a `TENS_MODE_STOP` command polled every pulse period | [`firmware/health-band-neuro/algorithms/tens_controller.c`](../../firmware/health-band-neuro/algorithms/tens_controller.c) |
| Simulator | Breath-test result after 3 s; no client timeout | [`apps/web/server/simulation.ts`](../../apps/web/server/simulation.ts) |
| Python SDK | Request timeout parameter, default 30 seconds (Swift client: same default) | [`api/sdks/python/eos_health/client.py`](../../api/sdks/python/eos_health/client.py), [`api/sdks/swift/Sources/EosHealth/EosHealthClient.swift`](../../api/sdks/swift/Sources/EosHealth/EosHealthClient.swift) |

## Pass, fail and not run

The repository's own rule file defines four states, `PASS`, `FAIL`, `NOT RUN` and `UNKNOWN`, and says a suite that skipped every relevant test is not a pass ([`VERIFY.md`](../../VERIFY.md)). ADR-208 adds that a timeout or a stub is never a pass, and that simulation is never hardware evidence. EI28 extends the rule to placeholder and all-skipped suites in component repositories.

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
  DIM -->|"simulation, demo or fallback mode"| PASSS["PASS (simulation only, not hardware, HC0 at most)"]
  DIM -->|"hardware on exact target"| PASSHW["PASS (hardware), none recorded today"]
```

How the existing checks map to this:

| Check | Current behaviour | Matches the rule? |
| --- | --- | --- |
| CI host tests | `--no-tests=error`, pinned test counts, `--timeout 120`, clean-tree assertion, `fail-fast: false` ([`.github/workflows/firmware-test.yml`](../../.github/workflows/firmware-test.yml)) | Yes, for the host-test dimension |
| CI `firmware-elf-gap` | Inverted check: success means the ELF still refuses to configure and names the missing files | Yes; it records a known gap and is not a firmware build pass |
| Host test trees with absent modules | Suites whose module source is absent are skipped at configure time with a warning; the CI count pin turns a drop into a failure ([`firmware/health-band-neuro/tests/CMakeLists.txt`](../../firmware/health-band-neuro/tests/CMakeLists.txt)) | Yes, while the count pin stays |
| L3 runner | Timeouts and exceptions are recorded as not passed; simulated OTA test cases have fixed passing outcomes and the report summarises all suites as passed in "HIL Simulation" mode ([`L3_VERIFICATION_REPORT.md`](../../L3_VERIFICATION_REPORT.md)) | Partly: timeouts are handled; simulated results are not kept apart from hardware results ([#116](https://github.com/embeddedos-org/eos-health/issues/116)) |
| Bring-up and calibration | Without `pylink` or `bleak` the scripts record a manual procedure or switch to simulation mode ([`prototype/hardware-l3/bringup/eos_bringup.py`](../../prototype/hardware-l3/bringup/eos_bringup.py), [`prototype/hardware-l3/calibration/factory_calibration.py`](../../prototype/hardware-l3/calibration/factory_calibration.py)) | Not a hardware pass; results need the simulation label (EI28) |
| Factory test, clinical analysis | `--demo` modes produce reports from synthetic data | Not hardware or clinical evidence; outputs must be labelled demo |
| Simulation scenarios | Exit `0` on failed scenarios unless `--ci` is given ([`simulation/ebuild/eos_ebuild_full_sim.py`](../../simulation/ebuild/eos_ebuild_full_sim.py)) | Only with `--ci` |

## Recovery and rollback

- **Firmware image.** The OTA manager writes slot 1, requests an MCUboot test upgrade (`boot_request_upgrade(BOOT_UPGRADE_TEST)`) and confirms with `boot_write_img_confirmed` on the next start; an unconfirmed image is reverted by MCUboot. The update manifest written by the release script carries `"rollback-on-failure": true` and `"min-battery-pct": 20` metadata ([`firmware/shared/ota/ota_manager.c`](../../firmware/shared/ota/ota_manager.c), [`firmware/build-system/eos_release.py`](../../firmware/build-system/eos_release.py)). None of this has run on a device.
- **Faults.** Crash recovery records the fault, resets through the hardware watchdog and, after three consecutive crash boots, enters safe boot with dedicated BLE advertising (`crash_enter_safe_boot`, `ble_start_safe_boot_advertising` in [`firmware/shared/crash-recovery/crash_recovery.c`](../../firmware/shared/crash-recovery/crash_recovery.c)).
- **Physical output.** A TENS session that ends for any reason ramps down, disables the H-bridge and sets the output current to zero ([`firmware/health-band-neuro/algorithms/tens_controller.c`](../../firmware/health-band-neuro/algorithms/tens_controller.c)). The design's protective state (baseline diagram 06 `PROTECTIVE`) and function-specific fault behaviour (ADR-207) are target requirements; no fault test exists.
- **Data.** Sensor records persist in a flash ring buffer with an overflow flag; non-critical records are dropped first when it is full ([`firmware/shared/data-buffer/data_buffer.h`](../../firmware/shared/data-buffer/data_buffer.h)); not verified on a device.
- **Repository state.** `run_all_checks.py` overwrites `VERIFICATION_REPORT.md`; recovery is through version control ([`README.md`](../../README.md), "L1 verification scripts").

## Logging

- Firmware modules use Zephyr logging (`LOG_MODULE_REGISTER`, `LOG_INF`, `LOG_WRN`, `LOG_ERR`), for example in [`firmware/shared/data-buffer/data_buffer.c`](../../firmware/shared/data-buffer/data_buffer.c) and [`firmware/health-band-neuro/algorithms/tens_controller.c`](../../firmware/health-band-neuro/algorithms/tens_controller.c).
- The web server logs to the console ([`apps/web/server/_core/index.ts`](../../apps/web/server/_core/index.ts), [`apps/web/server/simulation.ts`](../../apps/web/server/simulation.ts)).
- Python tools print coloured status lines and write Markdown, JSON, CSV or SQLite records.
- CI output is in GitHub Actions logs; no artifact is uploaded.

## Current state

- Firmware error handling follows Zephyr errno conventions, plus module-specific codes for OTA, faults, DSP and power; none has run on a device.
- CI already enforces the most important ADR-208 rules for host tests: zero tests is an error, a timeout is a failure and a dropped test count is a failure.
- Manual tools mix simulated and real-hardware semantics in one pass or fail result.

## Target state (v10.2.1)

- Runtime status and error codes are stable and namespaced, with unknown-code handling and retryability (EC17; home is open decision OD-4); application statuses distinguish received, authorised, accepted, executing, completed, rejected, expired and outcome unknown (`architecture.md` §5.2).
- Every test result is a typed EC06 receipt: pass, fail, blocked, not run, unsupported or cancelled; expected versus unexpected timeout; required versus advisory (ADR-208 decision 2; EI28).
- Update recovery follows the eBoot and eFirmware installation transaction: compatibility, rollback floor, trial boot against required function health, then confirm or recover (end-to-end stage 11; EC09; baseline diagram 05).
- The TENS output follows the control-authority states of baseline diagram 06 with a defined protective state and fault tests (ADR-207; register H09).

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| L3, bring-up, calibration and demo-mode tools do not separate simulated outcomes from hardware outcomes in their pass or fail results | [`prototype/test-runner/run_l3_verification.py`](../../prototype/test-runner/run_l3_verification.py); [`prototype/hardware-l3/calibration/factory_calibration.py`](../../prototype/hardware-l3/calibration/factory_calibration.py); [`firmware/shared/factory-test/eos_factory_test.py`](../../firmware/shared/factory-test/eos_factory_test.py) `--demo` | [eos-health#116](https://github.com/embeddedos-org/eos-health/issues/116); EI28 ([.github#61](https://github.com/embeddedos-org/.github/issues/61)) |
| No namespaced status and error codes; firmware, DSP, web and SDK each use their own scheme | Error model table above; EC17 row in the contract index | [eos-health#117](https://github.com/embeddedos-org/eos-health/issues/117) |
| Update recovery is designed locally instead of through the eBoot and eFirmware installation transaction | [`firmware/shared/ota/ota_manager.h`](../../firmware/shared/ota/ota_manager.h); [`firmware/build-system/eos_release.py`](../../firmware/build-system/eos_release.py) manifest metadata | [eos-health#106](https://github.com/embeddedos-org/eos-health/issues/106) |
