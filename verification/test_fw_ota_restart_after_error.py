"""OTA: a failed session can be restarted, a running one cannot."""

import unittest

import fw_host

PROGRAM = "#include <zephyr/kernel.h>\n" + fw_host.shared_source("ota/ota_manager.c") + r"""
const uint8_t eos_ota_public_key[32];
int eos_verify_ed25519(const uint8_t *m, size_t n, const uint8_t *s, const uint8_t *k) { return -1; }
uint8_t power_get_battery_percent(void) { return 100; }
void ble_notify_ota_status(uint8_t s, uint8_t e) { }
void ble_notify_ota_progress(uint8_t p) { }
void ble_notify_ota_retransmit(uint32_t o) { }

int main(void)
{
    uint8_t sha[32] = {0}, sig[64] = {0}, chunk[64] = {1, 2, 3};
    printf("start=%d\n", ota_init(128, sha, sig, NULL));
    printf("second_start=%d\n", ota_init(128, sha, sig, NULL) == -EBUSY);
    for (int i = 0; i < 3; i++) ota_write_chunk(0, chunk, sizeof(chunk), 0xBAD);
    printf("failed=%d\n", ota_get_state() == OTA_STATE_ERROR);
    printf("restart=%d\n", ota_init(128, sha, sig, NULL));
    printf("chunk=%d\n", ota_write_chunk(0, chunk, sizeof(chunk), crc32_ieee(chunk, sizeof(chunk))));
    return 0;
}
"""


class OtaRestartTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.got = fw_host.values(fw_host.run_c(PROGRAM))

    def test_running_session_refuses_a_second_start(self):
        self.assertEqual(self.got["start"], 0)
        self.assertEqual(self.got["second_start"], 1)

    def test_failed_session_can_be_restarted(self):
        self.assertEqual(self.got["failed"], 1)
        self.assertEqual(self.got["restart"], 0)
        self.assertEqual(self.got["chunk"], 0)


if __name__ == "__main__":
    unittest.main()
