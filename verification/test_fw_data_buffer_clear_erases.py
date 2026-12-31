"""Data buffer: records written after a clear are readable on NOR flash."""

import unittest

import fw_host

PROGRAM = "#include <zephyr/kernel.h>\n" + fw_host.shared_source("data-buffer/data_buffer.c") + r"""
static int calls, last;
static int cb(sensor_type_t t, uint8_t f, const uint8_t *d, uint16_t n, uint32_t ts)
{
    calls++;
    last = d[0];
    return 0;
}

int main(void)
{
    uint8_t a[4] = {0x55, 1, 2, 3}, b[4] = {0xAA, 4, 5, 6};
    fw_area.fa_size = DATA_BUF_SIZE;
    memset(fw_flash, 0xFF, sizeof(fw_flash));
    data_buffer_init();

    data_buffer_write(SENSOR_TYPE_HR, 0, a, sizeof(a));
    data_buffer_sync_start(cb);
    printf("first_calls=%d\nfirst_value=%d\n", calls, last);

    calls = last = 0;
    data_buffer_write(SENSOR_TYPE_SPO2, 0, b, sizeof(b));
    data_buffer_sync_start(cb);
    printf("second_calls=%d\nsecond_value=%d\n", calls, last);
    return 0;
}
"""


class ClearErasesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.got = fw_host.values(fw_host.run_c(PROGRAM))

    def test_first_record_is_delivered(self):
        self.assertEqual(self.got["first_calls"], 1)
        self.assertEqual(self.got["first_value"], 0x55)

    def test_record_written_after_a_sync_is_delivered(self):
        self.assertEqual(self.got["second_calls"], 1, "record lost after clear")
        self.assertEqual(self.got["second_value"], 0xAA)


if __name__ == "__main__":
    unittest.main()
