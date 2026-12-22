"""Crash-loop detection uses each crash's own uptime."""

import unittest

import fw_host

PROGRAM = "#include <zephyr/kernel.h>\n" + fw_host.shared_source("crash-recovery/crash_recovery.c") + r"""
void sensor_set_rate(sensor_rate_t r) { }
void ble_start_safe_boot_advertising(void) { }

/* What crash_recovery_init() compares with 3. */
static int after(const uint32_t *uptimes, int n)
{
    memset(fw_flash, 0xFF, sizeof(fw_flash));
    fw_nor = 0; /* plain RAM: #167's refused erase is not under test here */
    for (int i = 0; i < n; i++) {
        fw_uptime_ms = uptimes[i];
        crash_record(CRASH_TYPE_HARDFAULT, 0, 0, 0, 0);
    }
    return crash_get_log()->safe_boot_count;
}

int main(void)
{
    uint32_t loop[]  = {10050, 10000, 9990};
    uint32_t old[]   = {7200000, 5000, 5000, 5000};
    uint32_t rare[]  = {360000000, 360010000, 360020000, 360030000, 360040000};
    uint32_t mixed[] = {5000, 5000, 7200000, 5000};
    printf("loop=%d\nold=%d\nrare=%d\nmixed=%d\n", after(loop, 3), after(old, 4),
           after(rare, 5), after(mixed, 4));
    return 0;
}
"""


class CrashLoopTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.got = fw_host.values(fw_host.run_c(PROGRAM))

    def test_three_crashes_soon_after_boot(self):
        self.assertGreaterEqual(self.got["loop"], 3)

    def test_an_old_late_crash_does_not_hide_a_loop(self):
        self.assertGreaterEqual(self.got["old"], 3)

    def test_crashes_after_long_uptimes_are_not_a_loop(self):
        self.assertEqual(self.got["rare"], 0)

    def test_a_long_run_resets_the_count(self):
        self.assertEqual(self.got["mixed"], 1)


if __name__ == "__main__":
    unittest.main()
