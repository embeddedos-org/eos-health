"""The shared sources compile on their own against the Zephyr API they use."""

import os
import unittest

import fw_host


class SharedSourcesCompileTest(unittest.TestCase):
    def check(self, rel):
        # The real file, not fw_host.shared_source(), which works around
        # these very errors.
        path = os.path.join(fw_host.SHARED, rel)
        fw_host.run_c(f'#include <zephyr/kernel.h>\n#include "{path}"\n' + STUBS.get(rel, "")
                      + "int main(void) { return 0; }\n")

    def test_ota_manager(self):
        self.check("ota/ota_manager.c")

    def test_crash_recovery(self):
        self.check("crash-recovery/crash_recovery.c")

    def test_ble_manager(self):
        self.check("ble-stack/ble_manager.c")

    def test_power_manager(self):
        self.check("power/power_manager.c")

    def test_data_buffer(self):
        self.check("data-buffer/data_buffer.c")


# Functions and data the file links against and that live elsewhere.
STUBS = {
    "ota/ota_manager.c": """
const uint8_t eos_ota_public_key[32];
int eos_verify_ed25519(const uint8_t *m, size_t n, const uint8_t *s, const uint8_t *k) { return -1; }
uint8_t power_get_battery_percent(void) { return 100; }
void ble_notify_ota_status(uint8_t s, uint8_t e) { }
void ble_notify_ota_progress(uint8_t p) { }
void ble_notify_ota_retransmit(uint32_t o) { }
""",
    "crash-recovery/crash_recovery.c": """
void sensor_set_rate(sensor_rate_t r) { }
void ble_start_safe_boot_advertising(void) { }
""",
    "ble-stack/ble_manager.c": """
struct k_work sync_work;
const struct bt_gatt_attr eos_ecg_attr, eos_ppg_attr, eos_algo_attr, eos_ota_attr;
uint32_t data_buffer_get_record_count(void) { return 0; }
int data_buffer_write(sensor_type_t t, uint8_t f, const uint8_t *d, uint16_t n) { return 0; }
""",
    "power/power_manager.c": """
uint16_t nrf_adc_read_vbatt(void) { return 0; }
void sensor_set_rate(sensor_rate_t r) { }
void rtc_set_wakeup(uint32_t s) { }
void ble_set_conn_interval(uint16_t u) { }
void ble_enter_advertising_only(void) { }
void ble_disable(void) { }
""",
}


if __name__ == "__main__":
    unittest.main()
