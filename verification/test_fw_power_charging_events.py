"""Power manager: charging changes reach the application exactly once."""

import unittest

import fw_host

PROGRAM = "#include <zephyr/kernel.h>\n" + fw_host.shared_source("power/power_manager.c") + r"""
uint16_t nrf_adc_read_vbatt(void) { return 700; } /* about 3.7 V with the driver's formula */
void sensor_set_rate(sensor_rate_t r) { }
void rtc_set_wakeup(uint32_t s) { }
void ble_set_conn_interval(uint16_t u) { }
void ble_enter_advertising_only(void) { }
void ble_disable(void) { }

static int starts, ends;
static void on_event(power_event_t e)
{
    starts += (e == POWER_EVENT_CHARGING_START);
    ends   += (e == POWER_EVENT_CHARGING_COMPLETE);
}

static void show(const char *name)
{
    printf("%s_starts=%d\n%s_ends=%d\n%s_charging=%d\n", name, starts, name, ends, name,
           power_is_charging());
}

int main(void)
{
    fw_i2c_value = 0x00;
    power_manager_init(on_event);
    show("boot");
    fw_i2c_value = 0x08; power_update_battery(); power_update_battery();
    show("plugged");
    fw_i2c_rc = -EIO; power_update_battery();
    show("i2c_error");
    fw_i2c_rc = 0; fw_i2c_value = 0x20; power_update_battery(); power_update_battery();
    show("done");
    return 0;
}
"""


class ChargingEventsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.got = fw_host.values(fw_host.run_c(PROGRAM))

    def check(self, step, starts, ends, charging):
        self.assertEqual(self.got[step + "_starts"], starts)
        self.assertEqual(self.got[step + "_ends"], ends)
        self.assertEqual(self.got[step + "_charging"], charging)

    def test_nothing_is_sent_off_the_charger(self):
        self.check("boot", 0, 0, 0)

    def test_start_is_sent_once(self):
        self.check("plugged", 1, 0, 1)

    def test_failed_read_keeps_the_last_status(self):
        self.check("i2c_error", 1, 0, 1)

    def test_end_is_sent_once(self):
        self.check("done", 1, 1, 0)


if __name__ == "__main__":
    unittest.main()
