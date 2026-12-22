# Contributing — Zephyr development environment

This guide gets a new contributor from a blank machine to building and
running the Zephyr test suites in this repository, plus the companion
web app.

> **Scope note:** the firmware CMake trees are under active restructuring
> (see issues #2 and #3). This guide covers the standard Zephyr workflow;
> if a tree fails to configure, that is a known issue — file what you see
> rather than working around it. No `firmware/<device>/` folder is a Zephyr
> application today: none has a `CMakeLists.txt` or `prj.conf`. The Zephyr
> projects that exist are the two ztest suites in section 3.

## 1. Host prerequisites

| Tool | Minimum | Notes |
|---|---|---|
| OS | Ubuntu 22.04 LTS (or macOS 13+) | Windows: use WSL2 with Ubuntu 22.04 |
| Python | 3.10+ | Zephyr's `west` and build scripts run on it |
| `west` | latest | Zephyr's meta-tool: `pip install west` |
| Zephyr SDK | 0.16+ | Toolchains for ARM/RISC-V; see below |
| CMake | 3.20+ | `sudo apt install cmake` |
| Ninja | 1.10+ | `sudo apt install ninja-build` |
| DeviceTree compiler | 1.4.6+ | `sudo apt install device-tree-compiler` |
| Node.js | 20 LTS | For `apps/web/` |
| pnpm | 10.4.1 | For `apps/web/` — `corepack enable` picks the version pinned in `apps/web/package.json` |

Install the Zephyr host dependencies (Ubuntu):

```sh
sudo apt update
sudo apt install --no-install-recommends \
  git cmake ninja-build gperf ccache dfu-util device-tree-compiler wget \
  python3-dev python3-pip python3-setuptools python3-tk python3-wheel xz-utils \
  file make gcc gcc-multilib g++-multilib libsdl2-dev libmagic1
```

Install `west` and the Zephyr SDK:

```sh
pip install --user west
west --version   # sanity check

# SDK (check the version your Zephyr release needs)
wget https://github.com/zephyrproject-rtos/sdk-ng/releases/download/v0.16.9/zephyr-sdk-0.16.9_linux-x86_64.tar.xz
tar xf zephyr-sdk-0.16.9_linux-x86_64.tar.xz
cd zephyr-sdk-0.16.9 && ./setup.sh -t arm-zephyr-eabi -h -c && cd ..
```

Create a Zephyr workspace outside this repository. The repository has no
west manifest of its own, so use upstream Zephyr. The firmware sources
name Zephyr 3.6:

```sh
west init -m https://github.com/zephyrproject-rtos/zephyr --mr v3.6.0 ~/zephyrproject
cd ~/zephyrproject
west update                   # pulls Zephyr + modules (takes a few minutes)
west zephyr-export            # registers Zephyr CMake package
pip install --user -r zephyr/scripts/requirements.txt
export ZEPHYR_BASE=~/zephyrproject/zephyr
```

## 2. Hardware

| Item | Why |
|---|---|
| Nordic nRF52840 DK (PCA10056) | Primary reference board: BLE 5, USB, on-board J-Link |
| Medical sensor breakout(s) | e.g. MAX30102 (PPG) / MAX32664 — matches `firmware/health-band-neuro` |
| Logic analyzer | Saleae Logic 8 or compatible, for SPI/I2C bring-up traces |
| USB cables | One for the DK's J-Link USB, one for its USB-CDC UART |

You do not need hardware for the suites below: they run on `native_sim`
(Zephyr's host-native simulator, Linux only).

## 3. Build and run the test suites

Two modules have Zephyr ztest suites:

| Suite | Path |
|---|---|
| Data buffer | `firmware/shared/data-buffer/tests` |
| Provisioning crypto | `firmware/shared/provisioning/tests` |

From the root of this repository, with `ZEPHYR_BASE` set as above:

```sh
west build -b native_sim -d build/data-buffer firmware/shared/data-buffer/tests
west build -d build/data-buffer -t run

west build -b native_sim -d build/provisioning firmware/shared/provisioning/tests
west build -d build/provisioning -t run
```

The suites have no `testcase.yaml`, so `west twister` does not find them.

The tests that need no Zephyr installation (HEALTH-BAND Neuro signal
processing, shared constants) build with plain CMake; see
[Quick start](../README.md#quick-start).

There is no device image to flash yet; see [Status](../README.md#status).

## 4. Frontend apps

### Web (`apps/web/`)

```sh
cd apps/web
corepack enable
pnpm install
pnpm dev                 # dev server, default http://localhost:3000
pnpm test                # Vitest suites (what CI runs)
pnpm check               # TypeScript type check
pnpm build               # production build
```

### Mobile (`apps/mobile/`)

Specification only: there is no app source to install or run yet.

## 5. Before you open a PR

- [ ] The host tests pass, and the ztest suites if you touched those modules.
- [ ] New behavior has a test under the firmware tree's `tests/`.
- [ ] No secrets, keys, or patient data in the diff — ever. See
      [SECURITY-STANDARDS.md](../SECURITY-STANDARDS.md).
- [ ] Docs touched? Keep markdownlint clean (`npx markdownlint-cli '**/*.md'`).
- [ ] Link the issue your change resolves (`Closes #N`); one issue per PR.

## 6. Getting help

- [`firmware/shared/README.md`](../firmware/shared/README.md) — shared firmware module map.
- `docs/HIPAA_AND_FDA_COMPLIANCE.md` — the clinical-grade bar every change
  is held to; read before touching data paths.
- Open an issue with the `question` label if the guide led you astray —
  onboarding friction is a bug, and we fix it here.
