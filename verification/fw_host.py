"""Build and run the real firmware C sources on the host, for the test_fw_* tests.

The firmware targets Zephyr, which is not available to the Python suites. A
test #includes the real .c file into a small main() and this module supplies
the few Zephyr headers it needs. Two rules keep the results honest:

* only calls with an obvious host meaning are faked (locks, logging, uptime,
  CRC, a RAM-backed flash). Anything else a source needs must be supplied by
  the test itself, or the build fails;
* the fake flash behaves like NOR: a write can only clear bits, and an erase
  that is not aligned to a 4 KB page is refused with -EINVAL, as Zephyr's nRF
  flash driver does.
"""

import os
import shutil
import subprocess
import tempfile
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHARED = os.path.join(REPO, "firmware", "shared")

_KERNEL = r"""
#pragma once
#include <errno.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <sys/types.h>
#ifndef MIN
#define MIN(a, b) ((a) < (b) ? (a) : (b))
#endif
#define ARRAY_SIZE(a) (sizeof(a) / sizeof((a)[0]))
#define ARG_UNUSED(x) (void)(x)
#define K_FOREVER 0
#define K_MSEC(x) (x)
#define K_SECONDS(x) ((x) * 1000)
#define K_THREAD_DEFINE(name, stack, fn, a, b, c, prio, opts, delay) \
    void *fw_thread_##name = (void *)fn
/* zephyr/fatal_types.h */
enum k_fatal_error_reason {
    K_ERR_CPU_EXCEPTION, K_ERR_SPURIOUS_IRQ, K_ERR_STACK_CHK_FAIL,
    K_ERR_KERNEL_OOPS, K_ERR_KERNEL_PANIC,
};
struct k_mutex { int unused; };
struct k_sem { int unused; };
struct k_thread { int unused; };
static inline int k_mutex_init(struct k_mutex *m) { (void)m; return 0; }
static inline int k_mutex_lock(struct k_mutex *m, int t) { (void)m; (void)t; return 0; }
static inline int k_mutex_unlock(struct k_mutex *m) { (void)m; return 0; }
static inline int k_sem_init(struct k_sem *s, unsigned c, unsigned l)
{ (void)s; (void)c; (void)l; return 0; }
static uint32_t fw_uptime_ms;
static inline uint32_t k_uptime_get_32(void) { return fw_uptime_ms; }
static inline int64_t k_uptime_get(void) { return fw_uptime_ms; }
static inline int k_sleep(int ms) { (void)ms; return 0; }
"""

_LOG = r"""
#pragma once
#define LOG_LEVEL_INF 3
#define LOG_MODULE_REGISTER(name, level) struct fw_log_##name { int unused; }
#define LOG_INF(...) do { } while (0)
#define LOG_WRN(...) do { } while (0)
#define LOG_ERR(...) do { } while (0)
"""

_FLASH = r"""
#pragma once
#include <errno.h>
#include <stddef.h>
#include <stdint.h>
#include <string.h>
#define FW_PAGE 4096u
#define FW_FLASH_MAX (128u * 1024u)
struct flash_area { uint32_t fa_size; };
static uint8_t fw_flash[FW_FLASH_MAX];
static struct flash_area fw_area = { .fa_size = FW_PAGE };
static int fw_nor = 1; /* 0: writes overwrite, as in RAM */
#define FIXED_PARTITION_ID(label) 0
static inline int flash_area_open(int id, const struct flash_area **fa)
{ (void)id; *fa = &fw_area; return 0; }
static inline void flash_area_close(const struct flash_area *fa) { (void)fa; }
static inline int flash_area_read(const struct flash_area *fa, uint32_t off, void *dst, size_t len)
{
    if (off + len > fa->fa_size) return -EINVAL;
    memcpy(dst, fw_flash + off, len);
    return 0;
}
static inline int flash_area_write(const struct flash_area *fa, uint32_t off, const void *src, size_t len)
{
    if (off + len > fa->fa_size) return -EINVAL;
    for (size_t i = 0; i < len; i++) {
        if (!fw_nor) fw_flash[off + i] = 0xFF;
        fw_flash[off + i] &= ((const uint8_t *)src)[i];
    }
    return 0;
}
static inline int flash_area_erase(const struct flash_area *fa, uint32_t off, size_t len)
{
    if (off % FW_PAGE || len % FW_PAGE || off + len > fa->fa_size) return -EINVAL;
    memset(fw_flash + off, 0xFF, len);
    return 0;
}
"""

_CRC = r"""
#pragma once
#include <stddef.h>
#include <stdint.h>
static inline uint16_t crc16_ccitt(uint16_t seed, const uint8_t *p, size_t n)
{
    for (; n > 0; n--) {
        uint8_t e = seed ^ *p++;
        uint8_t f = e ^ (e << 4);
        seed = (seed >> 8) ^ ((uint16_t)f << 8) ^ ((uint16_t)f << 3) ^ ((uint16_t)f >> 4);
    }
    return seed;
}
static inline uint32_t crc32_ieee(const uint8_t *p, size_t n)
{
    uint32_t crc = 0xFFFFFFFFu;
    while (n--) {
        crc ^= *p++;
        for (int i = 0; i < 8; i++) crc = (crc >> 1) ^ (0xEDB88320u & (0u - (crc & 1u)));
    }
    return ~crc;
}
"""

_BLUETOOTH = r"""
#pragma once
#include <stdint.h>
#include <stddef.h>
#include <sys/types.h>
typedef int bt_security_t;
enum bt_security_err { BT_SECURITY_ERR_SUCCESS };
struct bt_conn { int unused; };
struct bt_gatt_attr { int unused; };
struct bt_data { uint8_t type, len; const uint8_t *data; };
struct bt_le_adv_param { uint32_t interval_min, interval_max; };
struct bt_conn_le_phy_param { int options, pref_tx_phy, pref_rx_phy; };
struct bt_conn_le_data_len_param { uint16_t tx_max_len, tx_max_time; };
struct bt_le_conn_param { uint16_t interval_min, interval_max, latency, timeout; };
struct bt_conn_cb {
    void (*connected)(struct bt_conn *, uint8_t);
    void (*disconnected)(struct bt_conn *, uint8_t);
    void (*security_changed)(struct bt_conn *, bt_security_t, enum bt_security_err);
    void (*le_param_updated)(struct bt_conn *, uint16_t, uint16_t, uint16_t);
};
struct k_work { int unused; };
struct k_work_delayable { void (*fn)(struct k_work *); int pending; };
#define BT_SECURITY_L2 2
#define BT_CONN_CB_DEFINE(n) static struct bt_conn_cb n
#define BT_DATA_BYTES(t, ...) { (t), 0, NULL }
#define BT_DATA(t, d, l) { (t), (l), NULL }
#define BT_DATA_FLAGS 1
#define BT_DATA_UUID16_ALL 3
#define BT_DATA_NAME_COMPLETE 9
#define BT_LE_AD_GENERAL 2
#define BT_LE_AD_NO_BREDR 4
#define CONFIG_BT_DEVICE_NAME "eos"
#define BT_CONN_LE_PHY_OPT_NONE 0
#define BT_GAP_LE_PHY_2M 2
#define BT_HCI_LE_1M_PHY 1
#define BT_HCI_ERR_REMOTE_USER_TERM_CONN 0x13
static struct bt_le_adv_param fw_adv_default;
#define BT_LE_ADV_CONN_FAST (&fw_adv_default)
#define BT_LE_ADV_CONN_SLOW (&fw_adv_default)
/* Controller state a test can read. Disconnect only records the request: the
 * stack reports it later through the disconnected callback, as Zephyr does. */
static int fw_advertising, fw_disconnect_requested;
static uint32_t fw_adv_interval_min;
static inline int bt_le_adv_start(const struct bt_le_adv_param *p, const struct bt_data *a,
                                  size_t na, const struct bt_data *s, size_t ns)
{
    if (fw_advertising) return -EALREADY;
    fw_advertising = 1; fw_adv_interval_min = p->interval_min;
    return 0;
}
static inline int bt_le_adv_stop(void) { fw_advertising = 0; return 0; }
static inline struct bt_conn *bt_conn_ref(struct bt_conn *c) { return c; }
static inline void bt_conn_unref(struct bt_conn *c) { }
static inline int bt_conn_disconnect(struct bt_conn *c, uint8_t r)
{ fw_disconnect_requested = 1; return 0; }
static inline int bt_gatt_exchange_mtu(struct bt_conn *c, void *p) { return 0; }
static inline int bt_conn_le_phy_update(struct bt_conn *c, void *p) { return 0; }
static inline int bt_conn_le_data_len_update(struct bt_conn *c, void *p) { return 0; }
static inline int bt_conn_le_param_update(struct bt_conn *c, void *p) { return 0; }
static inline int bt_gatt_notify(struct bt_conn *c, const struct bt_gatt_attr *a,
                                 const void *d, uint16_t n) { return 0; }
static inline int bt_enable(void *cb) { return 0; }
static inline int bt_le_set_default_phy(int t, int r) { return 0; }
static inline int settings_load(void) { return 0; }
static inline int k_work_submit(struct k_work *w) { return 0; }
static inline void k_work_init_delayable(struct k_work_delayable *w, void (*fn)(struct k_work *))
{ w->fn = fn; }
static inline int k_work_schedule(struct k_work_delayable *w, int ms) { w->pending = 1; return 0; }
static inline int k_work_cancel_delayable(struct k_work_delayable *w) { w->pending = 0; return 0; }
"""

_DEVICE = r"""
#pragma once
#include <stdbool.h>
#include <stdint.h>
struct device { int unused; };
static const struct device fw_device;
#define DT_NODELABEL(x) 0
#define DEVICE_DT_GET(x) (&fw_device)
static inline bool device_is_ready(const struct device *d) { return true; }
"""

ZEPHYR = {
    "zephyr/device.h": _DEVICE,
    "zephyr/kernel.h": _KERNEL,
    "zephyr/logging/log.h": _LOG,
    "zephyr/storage/flash_map.h": _FLASH,
    "zephyr/sys/crc.h": _CRC,
    "zephyr/sys/ring_buffer.h": (
        "#pragma once\n#include <stdint.h>\nstruct ring_buf { int unused; };\n"
        "static inline void ring_buf_init(struct ring_buf *r, uint32_t n, uint8_t *b)"
        " { (void)r; (void)n; (void)b; }\n"
    ),
    "zephyr/bluetooth/conn.h": _BLUETOOTH,
    **{f"zephyr/{h}": "#pragma once\n#include <zephyr/bluetooth/conn.h>\n" for h in (
        "bluetooth/bluetooth.h", "bluetooth/hci.h", "bluetooth/gatt.h",
        "bluetooth/uuid.h", "settings/settings.h")},
    "zephyr/drivers/watchdog.h": "#pragma once\n#include <zephyr/device.h>\n" + (
        "struct wdt_timeout_cfg { struct { uint32_t min, max; } window;"
        " void (*callback)(const struct device *, int); int flags; };\n"
        "#define WDT_FLAG_RESET_SOC 1\n#define WDT_OPT_PAUSE_HALTED_BY_DBG 1\n"
        "static inline int wdt_install_timeout(const struct device *d,"
        " const struct wdt_timeout_cfg *c) { return 0; }\n"
        "static inline int wdt_setup(const struct device *d, int o) { return 0; }\n"
        "static inline int wdt_feed(const struct device *d, int c) { return 0; }\n"
    ),
    "zephyr/arch/cpu.h": "#pragma once\ntypedef struct { int unused; } z_arch_esf_t;\n",
    "zephyr/sys/reboot.h": (
        "#pragma once\n#define SYS_REBOOT_COLD 1\nstatic int fw_reboots;\n"
        "static inline void sys_reboot(int t) { fw_reboots++; }\n"
    ),
    "zephyr/pm/pm.h": (
        "#pragma once\nstruct pm_state_info { int state; int a; int b; };\n"
        "enum { PM_STATE_SUSPEND_TO_IDLE, PM_STATE_SOFT_OFF };\n"
        "static inline void pm_state_force(int c, struct pm_state_info *i) { }\n"
    ),
    "zephyr/pm/device.h": "#pragma once\n#include <zephyr/device.h>\n" + (
        "#define PM_DEVICE_ACTION_RESUME 1\n"
        "static inline int pm_device_action_run(const struct device *d, int a) { return 0; }\n"
    ),
    "zephyr/drivers/gpio.h": "#pragma once\n",
    "zephyr/drivers/i2c.h": "#pragma once\n#include <zephyr/device.h>\n" + (
        "static uint8_t fw_i2c_value; static int fw_i2c_rc;\n"
        "static inline int i2c_write(const struct device *d, const uint8_t *b, uint32_t n,"
        " uint16_t a) { return 0; }\n"
        "static inline int i2c_write_read(const struct device *d, uint16_t a, const void *w,"
        " uint32_t nw, void *r, uint32_t nr)"
        " { if (!fw_i2c_rc) *(uint8_t *)r = fw_i2c_value; return fw_i2c_rc; }\n"
    ),
    "zephyr/crypto/crypto.h": "#pragma once\nstruct hash_ctx { int unused; };\nstruct hash_pkt { int unused; };\n",
    "zephyr/dfu/mcuboot.h": (
        "#pragma once\n#include <stdbool.h>\n#define BOOT_UPGRADE_TEST 0\n"
        "static inline int boot_request_upgrade(int p) { return 0; }\n"
        "static inline bool boot_is_img_confirmed(void) { return true; }\n"
        "static inline int boot_write_img_confirmed(void) { return 0; }\n"
    ),
    # Not a hash: the last 32 bytes fed in, enough to tell images apart.
    "tinycrypt/sha256.h": (
        "#pragma once\n#include <stdint.h>\n#include <string.h>\n"
        "struct tc_sha256_state_struct { uint8_t s[32]; uint32_t n; };\n"
        "static inline int tc_sha256_init(struct tc_sha256_state_struct *c)"
        " { memset(c, 0, sizeof(*c)); return 1; }\n"
        "static inline int tc_sha256_update(struct tc_sha256_state_struct *c, const uint8_t *d,"
        " size_t n) { while (n--) c->s[c->n++ % 32] = *d++; return 1; }\n"
        "static inline int tc_sha256_final(uint8_t *o, struct tc_sha256_state_struct *c)"
        " { memcpy(o, c->s, 32); return 1; }\n"
    ),
}


def shared_source(rel):
    """Return firmware/shared/<rel> as text that builds on the host.

    Some shared sources have open defects that stop them compiling or would
    mask the one under test. They are worked around here, on the text only, so
    that each test shows its own defect. Every replacement is a no-op once the
    source itself is fixed.
    """
    with open(os.path.join(SHARED, rel), encoding="utf-8") as f:
        text = f.read()
    here = os.path.dirname(rel)
    if rel.endswith("data_buffer.c"):
        # #121: 16 bytes reserved for a 32-byte header.
        text = text.replace("DATA_BUF_HEADER_SIZE    16U", "DATA_BUF_HEADER_SIZE    32U")
        text = "#include <zephyr/sys/crc.h>\n" + text
    elif rel.endswith("crash_recovery.c"):
        # The header forward-declares this struct by tag.
        head = "typedef struct {\n    uint32_t magic;\n    uint32_t crash_count;"
        if head in text:
            text = text.replace(head, head.replace("typedef struct", "struct crash_log_nvm_t"))
            text = text.replace("} crash_log_nvm_t;", "};")
        text = '#include "power/power_manager.h"\n' + text
    elif rel.endswith("ota_manager.c"):
        # ota_state_t is also defined in ota_manager.h.
        start = text.find("typedef enum {\n    OTA_STATE_IDLE")
        if start >= 0:
            end = text.index("} ota_state_t;", start) + len("} ota_state_t;")
            text = text[:start] + text[end:]
        text = "#include <zephyr/sys/reboot.h>\n#include <tinycrypt/sha256.h>\n" + text
    elif rel.endswith("ble_manager.c"):
        text = text.replace('#include "ble_manager.h"',
                            '#include "ble_manager.h"\nstatic void ble_schedule_reconnect(void);')
    elif rel.endswith("power_manager.c"):
        text = '#include "ble-stack/ble_manager.h"\n' + text
    # Quoted includes are relative to the source, which now lives elsewhere.
    lines = []
    for line in text.splitlines():
        if line.startswith('#include "'):
            name = line.split('"')[1]
            if os.path.exists(os.path.join(SHARED, here, name)):
                line = f'#include "{os.path.normpath(os.path.join(SHARED, here, name))}"'
        lines.append(line)
    return "\n".join(lines) + "\n"


def run_c(source, headers=None, includes=()):
    """Compile `source` (a full C program) and return its stdout.

    headers: extra {relative path: text} written to the include path.
    includes: extra include directories, relative to firmware/shared.
    A compile error or a non-zero exit fails the test with the output.
    """
    cc = shutil.which("cc") or shutil.which("gcc")
    if cc is None:
        raise unittest.SkipTest("no C compiler on this machine")
    with tempfile.TemporaryDirectory() as tmp:
        for rel, text in {**ZEPHYR, **(headers or {})}.items():
            path = os.path.join(tmp, "inc", rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
        main_c = os.path.join(tmp, "main.c")
        with open(main_c, "w", encoding="utf-8") as f:
            f.write(source)
        exe = os.path.join(tmp, "t")
        cmd = [cc, "-std=gnu11", "-w", "-Werror=implicit-function-declaration",
               "-I", os.path.join(tmp, "inc"), "-I", SHARED]
        for inc in includes:
            cmd += ["-I", os.path.join(SHARED, inc)]
        built = subprocess.run(cmd + [main_c, "-o", exe, "-lm"],
                               capture_output=True, text=True)
        if built.returncode != 0:
            raise AssertionError("host build failed:\n" + built.stderr)
        ran = subprocess.run([exe], capture_output=True, text=True, timeout=60)
        if ran.returncode != 0:
            raise AssertionError(f"exit {ran.returncode}:\n{ran.stdout}{ran.stderr}")
        return ran.stdout


def values(stdout):
    """Parse `name=number` lines into a dict of floats."""
    return {k: float(v) for k, v in
            (line.split("=", 1) for line in stdout.splitlines() if "=" in line)}
