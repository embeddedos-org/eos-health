"""Crash log: Zephyr fatal reasons are stored as the matching crash type."""

import unittest

import fw_host

PROGRAM = "#include <zephyr/kernel.h>\n" + fw_host.shared_source("crash-recovery/crash_recovery.c") + r"""
void sensor_set_rate(sensor_rate_t r) { }
void ble_start_safe_boot_advertising(void) { }

static int stored(unsigned int reason)
{
    memset(fw_flash, 0xFF, sizeof(fw_flash));
    k_sys_fatal_error_handler(reason, NULL);
    return crash_get_log()->entries[0].type;
}

int main(void)
{
    printf("cpu=%d\n", stored(K_ERR_CPU_EXCEPTION) == CRASH_TYPE_HARDFAULT);
    printf("stack=%d\n", stored(K_ERR_STACK_CHK_FAIL) == CRASH_TYPE_STACK_OVF);
    printf("panic=%d\n", stored(K_ERR_KERNEL_PANIC) == CRASH_TYPE_ASSERT);
    printf("reboots=%d\n", fw_reboots);
    return 0;
}
"""


class FaultReasonTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.got = fw_host.values(fw_host.run_c(PROGRAM))

    def test_cpu_exception_is_not_a_watchdog_reset(self):
        self.assertEqual(self.got["cpu"], 1)

    def test_stack_overflow(self):
        self.assertEqual(self.got["stack"], 1)

    def test_panic(self):
        self.assertEqual(self.got["panic"], 1)

    def test_handler_still_reboots(self):
        self.assertEqual(self.got["reboots"], 3)


if __name__ == "__main__":
    unittest.main()
