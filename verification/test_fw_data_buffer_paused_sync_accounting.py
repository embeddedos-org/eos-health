"""Data buffer: a sync that stops part-way keeps the counters and records right."""

import unittest

import fw_host

PROGRAM = "#include <zephyr/kernel.h>\n" + fw_host.shared_source("data-buffer/data_buffer.c") + r"""
static int calls, fail_at, fail_rc, delivered;
static int cb(sensor_type_t t, uint8_t f, const uint8_t *d, uint16_t n, uint32_t ts)
{
    if (++calls >= fail_at) return fail_rc;
    delivered = delivered * 10 + d[0];
    return 0;
}

static void run(const char *name, int rc)
{
    memset(fw_flash, 0xFF, sizeof(fw_flash));
    memset(&buf_state, 0, sizeof(buf_state)); /* as after a reset */
    data_buffer_init();
    for (uint8_t i = 1; i <= 3; i++) data_buffer_write(SENSOR_TYPE_HR, 0, &i, 1);

    calls = delivered = 0; fail_at = 2; fail_rc = rc;
    printf("%s_first=%d\n", name, data_buffer_sync_start(cb));
    printf("%s_left=%u\n%s_bytes=%u\n", name, data_buffer_get_record_count(),
           name, data_buffer_get_bytes_used());

    /* With a wrong count the next sync reads past the last record (#134). */
    calls = 0; fail_at = 100;
    if (data_buffer_get_record_count() == 2) data_buffer_sync_start(cb);
    printf("%s_calls=%d\n%s_delivered=%d\n", name, calls, name, delivered);
}

int main(void)
{
    fw_area.fa_size = DATA_BUF_SIZE;
    run("eagain", -EAGAIN);
    run("notconn", -ENOTCONN);
    printf("EAGAIN=%d\nENOTCONN=%d\n", -EAGAIN, -ENOTCONN);
    return 0;
}
"""


class PausedSyncTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.got = fw_host.values(fw_host.run_c(PROGRAM))

    def check(self, name, rc):
        self.assertEqual(self.got[name + "_first"], self.got[rc])
        self.assertEqual(self.got[name + "_left"], 2)
        self.assertEqual(self.got[name + "_bytes"], 2 * (8 + 1 + 2))
        self.assertEqual(self.got[name + "_calls"], 2)
        self.assertEqual(self.got[name + "_delivered"], 123)

    def test_congestion_takes_sent_records_off_the_count(self):
        self.check("eagain", "EAGAIN")

    def test_lost_connection_keeps_undelivered_records(self):
        self.check("notconn", "ENOTCONN")


if __name__ == "__main__":
    unittest.main()
