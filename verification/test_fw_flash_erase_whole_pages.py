"""Crash log and provisioning erase whole flash pages."""

import unittest

import fw_host

CRASH = "#include <zephyr/kernel.h>\n" + fw_host.shared_source("crash-recovery/crash_recovery.c") + r"""
void sensor_set_rate(sensor_rate_t r) { }
void ble_start_safe_boot_advertising(void) { }

int main(void)
{
    memset(fw_flash, 0xFF, sizeof(fw_flash));
    fw_uptime_ms = 100000;
    crash_record(CRASH_TYPE_ASSERT, 0xAAAAAAAA, 0, 0, 0);
    fw_uptime_ms = 300000;
    crash_record(CRASH_TYPE_HARDFAULT, 0x55555555, 0, 0, 0);
    crash_log_nvm_t *log = crash_get_log();
    printf("count=%u\nentries=%u\nsecond_pc_ok=%d\n", log ? log->crash_count : 0,
           log ? log->entry_count : 0, log && log->entries[1].pc == 0x55555555);
    crash_clear_log();
    printf("cleared=%d\n", crash_get_log() == NULL);
    return 0;
}
"""

PROVISIONING = "#include <zephyr/kernel.h>\n" + fw_host.shared_source("provisioning/provisioning.c") + r"""
int main(void)
{
    static prov_data_t d;
    memset(fw_flash, 0x00, sizeof(fw_flash)); /* an earlier record */
    strcpy(d.serial_number, "EHR-2026-000001");
    printf("write=%d\n", provisioning_write(&d));
    printf("magic_ok=%d\n", ((prov_data_t *)fw_flash)->magic == PROV_MAGIC);
    return 0;
}
"""

# The GATT and identity calls are not exercised here; they only have to build.
BT_EXTRA = {"zephyr/bluetooth/bluetooth.h": r"""
#pragma once
#include <zephyr/bluetooth/conn.h>
typedef struct { uint8_t type; struct { uint8_t val[6]; } a; } bt_addr_le_t;
#define BT_ADDR_LE_RANDOM 1
#define BT_SECURITY_L3 3
#define BT_GATT_ERR(e) (-(e))
#define BT_ATT_ERR_AUTHENTICATION 5
#define BT_ATT_ERR_INVALID_ATTRIBUTE_LEN 13
#define BT_ATT_ERR_UNLIKELY_ERR 14
#define BT_ATT_ERR_WRITE_NOT_PERMITTED 3
static inline int bt_id_create(bt_addr_le_t *a, void *irk) { return 0; }
static inline int bt_conn_get_security(struct bt_conn *c) { return 0; }
"""}


class WholePageEraseTest(unittest.TestCase):
    def test_second_crash_is_stored_correctly(self):
        got = fw_host.values(fw_host.run_c(CRASH))
        self.assertEqual(got["entries"], 2)
        self.assertEqual(got["second_pc_ok"], 1)
        self.assertEqual(got["cleared"], 1)

    def test_provisioning_write_succeeds_over_an_old_record(self):
        got = fw_host.values(fw_host.run_c(PROVISIONING, headers=BT_EXTRA))
        self.assertEqual(got["write"], 0)
        self.assertEqual(got["magic_ok"], 1)


if __name__ == "__main__":
    unittest.main()
