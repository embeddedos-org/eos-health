"""OTA: repeated and missing chunks do not corrupt the completion count."""

import unittest

import fw_host

PROGRAM = "#include <zephyr/kernel.h>\n" + fw_host.shared_source("ota/ota_manager.c") + r"""
const uint8_t eos_ota_public_key[32];
static int verified;
int eos_verify_ed25519(const uint8_t *m, size_t n, const uint8_t *s, const uint8_t *k)
{ verified++; return 0; }
uint8_t power_get_battery_percent(void) { return 100; }
void ble_notify_ota_status(uint8_t s, uint8_t e) { }
void ble_notify_ota_progress(uint8_t p) { }
static int resend = -1;
void ble_notify_ota_retransmit(uint32_t o) { resend = o; }

static uint8_t image[96];
static int send(int chunk)
{
    return ota_write_chunk(chunk * 32, image + chunk * 32, 32, crc32_ieee(image + chunk * 32, 32));
}

static void start(void)
{
    uint8_t sha[32], sig[64] = {0};
    struct tc_sha256_state_struct st;
    for (int i = 0; i < 96; i++) image[i] = i + 1;
    tc_sha256_init(&st);
    tc_sha256_update(&st, image, sizeof(image));
    tc_sha256_final(sha, &st);
    memset(&ota_ctx, 0, sizeof(ota_ctx));
    verified = 0;
    ota_init(sizeof(image), sha, sig, NULL);
}

int main(void)
{
    start();
    send(0); send(1);
    printf("repeat=%d\n", send(1));
    printf("last=%d\n", send(2));
    printf("repeat_ok=%d\n", verified == 1 && !memcmp(fw_flash, image, 96));

    start();
    send(0);
    int gap = send(2); /* before the printf: its arguments have no fixed order */
    printf("gap=%d\nresend=%d\n", gap == -EAGAIN, resend);
    send(1);
    send(2);
    printf("gap_ok=%d\n", verified == 1 && !memcmp(fw_flash, image, 96));
    return 0;
}
"""


class OtaChunkOrderTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.got = fw_host.values(fw_host.run_c(PROGRAM))

    def test_repeated_chunk_is_not_counted_again(self):
        self.assertEqual(self.got["repeat"], 0)
        self.assertEqual(self.got["last"], 0)
        self.assertEqual(self.got["repeat_ok"], 1)

    def test_gap_requests_the_missing_offset(self):
        self.assertEqual(self.got["gap"], 1)
        self.assertEqual(self.got["resend"], 32)
        self.assertEqual(self.got["gap_ok"], 1)


if __name__ == "__main__":
    unittest.main()
