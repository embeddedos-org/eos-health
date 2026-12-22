"""BLE manager: sleep and off modes survive the disconnect they cause."""

import unittest

import fw_host

PROGRAM = "#include <zephyr/kernel.h>\n" + fw_host.shared_source("ble-stack/ble_manager.c") + r"""
struct k_work sync_work;
const struct bt_gatt_attr eos_ecg_attr, eos_ppg_attr, eos_algo_attr, eos_ota_attr;
uint32_t data_buffer_get_record_count(void) { return 0; }
int data_buffer_write(sensor_type_t t, uint8_t f, const uint8_t *d, uint16_t n) { return 0; }

static struct bt_conn peer;

static void boot(int with_phone)
{
    memset(&ble_ctx, 0, sizeof(ble_ctx));
    fw_advertising = fw_disconnect_requested = 0;
    reconnect_work.pending = 0;
    ble_manager_init(NULL);
    if (with_phone) {
        fw_advertising = 0; /* the controller stops when a peer connects */
        conn_callbacks.connected(&peer, 0);
    }
}

/* Let the stack deliver what was requested, then run due work. */
static void settle(void)
{
    if (fw_disconnect_requested) {
        fw_disconnect_requested = 0;
        conn_callbacks.disconnected(&peer, 0x16);
    }
    if (reconnect_work.pending) {
        reconnect_work.pending = 0;
        reconnect_work.fn(NULL);
    }
}

static void show(const char *name)
{
    printf("%s_adv=%d\n%s_interval=%u\n%s_state=%d\n", name, fw_advertising, name,
           fw_adv_interval_min, name, ble_get_state());
}

int main(void)
{
    printf("SLOW=%d\nFAST=%d\nOFF=%d\n", BLE_ADV_SLOW_MIN, BLE_ADV_INTERVAL_MIN, BLE_STATE_OFF);
    boot(1); ble_enter_advertising_only(); settle(); show("sleep_connected");
    boot(0); ble_enter_advertising_only(); settle(); show("sleep_idle");
    boot(1); ble_disable(); settle(); show("off");
    boot(1); conn_callbacks.disconnected(&peer, 0x08); settle(); show("lost");
    return 0;
}
"""


class BleLowPowerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.got = fw_host.values(fw_host.run_c(PROGRAM))

    def test_sleep_with_a_phone_connected_advertises_slowly(self):
        self.assertEqual(self.got["sleep_connected_adv"], 1)
        self.assertEqual(self.got["sleep_connected_interval"], self.got["SLOW"])

    def test_sleep_without_a_connection_advertises_slowly(self):
        self.assertEqual(self.got["sleep_idle_adv"], 1)
        self.assertEqual(self.got["sleep_idle_interval"], self.got["SLOW"])

    def test_off_stays_off(self):
        self.assertEqual(self.got["off_adv"], 0)
        self.assertEqual(self.got["off_state"], self.got["OFF"])

    def test_lost_connection_still_advertises_fast(self):
        self.assertEqual(self.got["lost_adv"], 1)
        self.assertEqual(self.got["lost_interval"], self.got["FAST"])


if __name__ == "__main__":
    unittest.main()
