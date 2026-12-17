/*
 * Ztest suite for the data-buffer module (firmware/shared/data-buffer/).
 *
 * Covers the eOS-Health #8 acceptance cases against the real implementation
 * on the flash_simulator (see app.overlay): initialization (fresh and
 * restore), normal read/write via the sync path, input validation, buffer
 * overflow policy, and clear.
 *
 * NOTE: data_buffer_drop_oldest_noncritical() is declared and called for the
 * critical-write path but never defined, so the suite deliberately does not
 * exercise DATA_FLAG_CRITICAL writes — that path cannot link until the
 * function is implemented (filed separately).
 *
 * Build: west build -b native_sim firmware/shared/data-buffer/tests
 * Run:   west build -t run
 */
#include <zephyr/ztest.h>
#include <zephyr/storage/flash_map.h>
#include <zephyr/sys/crc.h>
#include <string.h>

#include "data_buffer.h"

/* Fresh init + clear before every test: the flash simulator persists across
 * tests in one run, so each test starts from a known-empty buffer. */
static void data_buffer_setup(void *fixture)
{
	ARG_UNUSED(fixture);

	zassert_equal(data_buffer_init(), 0, "setup init failed");
	data_buffer_clear();
}

ZTEST_SUITE(data_buffer, NULL, data_buffer_setup, NULL, NULL, NULL);

/* ── init ─────────────────────────────────────────────────────────── */

ZTEST(data_buffer, test_init_fresh_starts_empty)
{
	int rc = data_buffer_init();

	zassert_equal(rc, 0, "init failed: %d", rc);
	zassert_equal(data_buffer_get_record_count(), 0U);
	zassert_equal(data_buffer_get_bytes_used(), 0U);
	zassert_false(data_buffer_is_overflow());
}

ZTEST(data_buffer, test_init_restores_existing_header)
{
	uint8_t payload[] = {0xAA, 0xBB};

	zassert_equal(data_buffer_init(), 0);
	zassert_equal(data_buffer_write(SENSOR_TYPE_HR, 0, payload,
					sizeof(payload)), 0);

	/* Re-init must restore, not wipe, the persisted header. */
	zassert_equal(data_buffer_init(), 0);
	zassert_equal(data_buffer_get_record_count(), 1U);
	zassert_true(data_buffer_get_bytes_used() > 0U);

	data_buffer_clear();
}

/* ── write / read (via the sync path) ─────────────────────────────── */

static uint8_t  captured_data[128];
static uint16_t captured_len;
static sensor_type_t captured_type;
static uint8_t  captured_flags;
static int      capture_calls;

static int capture_cb(sensor_type_t type, uint8_t flags, const uint8_t *data,
		      uint16_t len, uint32_t timestamp_ms)
{
	ARG_UNUSED(timestamp_ms);

	captured_type = type;
	captured_flags = flags;
	captured_len = len;
	memcpy(captured_data, data, len);
	capture_calls++;
	return 0;
}

ZTEST(data_buffer, test_write_then_sync_delivers_record)
{
	uint8_t payload[] = {1, 2, 3, 4, 5};

	zassert_equal(data_buffer_init(), 0);
	zassert_equal(data_buffer_write(SENSOR_TYPE_PPG, DATA_FLAG_ALERT,
					payload, sizeof(payload)), 0);
	zassert_equal(data_buffer_get_record_count(), 1U);

	capture_calls = 0;
	zassert_equal(data_buffer_sync_start(capture_cb), 0);
	zassert_equal(capture_calls, 1);
	zassert_equal(captured_type, SENSOR_TYPE_PPG);
	zassert_equal(captured_flags, DATA_FLAG_ALERT);
	zassert_equal(captured_len, sizeof(payload));
	zassert_mem_equal(captured_data, payload, sizeof(payload));

	/* Successful sync drains the buffer. */
	zassert_equal(data_buffer_get_record_count(), 0U);
}

ZTEST(data_buffer, test_write_rejects_oversize_record)
{
	uint8_t big[129];

	zassert_equal(data_buffer_init(), 0);
	zassert_equal(data_buffer_write(SENSOR_TYPE_ECG, 0, big, sizeof(big)),
		      -EINVAL);
	zassert_equal(data_buffer_get_record_count(), 0U);
}

static int congested_cb(sensor_type_t type, uint8_t flags,
			const uint8_t *data, uint16_t len,
			uint32_t timestamp_ms)
{
	ARG_UNUSED(type);
	ARG_UNUSED(flags);
	ARG_UNUSED(data);
	ARG_UNUSED(len);
	ARG_UNUSED(timestamp_ms);

	/* Simulate BLE congestion on the first record. */
	return -EAGAIN;
}

ZTEST(data_buffer, test_sync_paused_on_eagain_keeps_unacked_records)
{
	uint8_t payload[] = {0x11};

	zassert_equal(data_buffer_init(), 0);
	zassert_equal(data_buffer_write(SENSOR_TYPE_HR, 0, payload,
					sizeof(payload)), 0);

	/* BLE congested: sync pauses and the record stays buffered. */
	zassert_equal(data_buffer_sync_start(congested_cb), -EAGAIN);
	zassert_equal(data_buffer_get_record_count(), 1U);

	/* Next connection: the record is still there and syncs fine. */
	capture_calls = 0;
	zassert_equal(data_buffer_sync_start(capture_cb), 0);
	zassert_equal(capture_calls, 1);
	zassert_equal(captured_type, SENSOR_TYPE_HR);
}

/* ── corrupt record length (#134) ─────────────────────────────────── */

/* Store one record at off as [type][flags][len:2][ts:4][data][crc16:2],
 * the format data_buffer_write() uses. */
static void put_record(const struct flash_area *fa, uint32_t off, uint8_t type,
		       uint8_t flags, uint16_t len_field, const uint8_t *data,
		       uint16_t len)
{
	uint8_t hdr[8] = {type, flags, (uint8_t)(len_field & 0xFF),
			  (uint8_t)(len_field >> 8), 1, 0, 0, 0};
	uint16_t crc = crc16_ccitt(0xFFFF, hdr, sizeof(hdr));

	crc = crc16_ccitt(crc, data, len);
	zassert_equal(flash_area_write(fa, off, hdr, sizeof(hdr)), 0);
	zassert_equal(flash_area_write(fa, off + sizeof(hdr), data, len), 0);
	zassert_equal(flash_area_write(fa, off + sizeof(hdr) + len, &crc, 2), 0);
}

/* A record whose stored length is above RECORD_MAX_DATA (128) is corrupt:
 * data_buffer_write() refuses such records. Sync used to read that many
 * bytes into a 128-byte stack buffer. Now it sends the records before the
 * corrupt one, discards the rest, and reports -EIO. */
ZTEST(data_buffer, test_sync_rejects_corrupt_record_length)
{
	const struct flash_area *fa;
	data_buf_header_t hdr;
	uint8_t good[] = {0x11, 0x22};
	uint8_t junk[16];

	memset(junk, 0x5A, sizeof(junk));

	/* Take the magic and the first record offset from a freshly cleared
	 * buffer, so the test does not depend on the layout's constants. */
	zassert_equal(data_buffer_init(), 0);
	data_buffer_clear();
	zassert_equal(flash_area_open(FIXED_PARTITION_ID(data_buffer_partition),
				      &fa), 0);
	zassert_equal(flash_area_read(fa, 0, &hdr, sizeof(hdr)), 0);
	uint32_t start = hdr.read_offset;
	uint32_t good_total = 8U + sizeof(good) + 2U;

	/* Two records: a valid one, then one whose length field says 600.
	 * Only magic..record_count (16 bytes) of the header is written, so it
	 * cannot overlap the first record in any layout. */
	hdr.write_offset = start + good_total + 8U + sizeof(junk) + 2U;
	hdr.record_count = 2U;
	zassert_equal(flash_area_erase(fa, 0, fa->fa_size), 0);
	zassert_equal(flash_area_write(fa, 0, &hdr, 16), 0);
	put_record(fa, start, SENSOR_TYPE_HR, 0, sizeof(good), good,
		   sizeof(good));
	put_record(fa, start + good_total, SENSOR_TYPE_ECG, 0, 600U, junk,
		   sizeof(junk));
	flash_area_close(fa);

	zassert_equal(data_buffer_init(), 0);
	zassert_equal(data_buffer_get_record_count(), 2U);

	capture_calls = 0;
	zassert_equal(data_buffer_sync_start(capture_cb), -EIO);
	zassert_equal(capture_calls, 1);
	zassert_equal(captured_type, SENSOR_TYPE_HR);
	zassert_equal(captured_len, sizeof(good));
	zassert_mem_equal(captured_data, good, sizeof(good));
	zassert_equal(data_buffer_get_record_count(), 0U);
	zassert_true(data_buffer_is_overflow());

	/* The buffer is usable again. */
	zassert_equal(data_buffer_write(SENSOR_TYPE_SPO2, 0, good,
					sizeof(good)), 0);
	capture_calls = 0;
	zassert_equal(data_buffer_sync_start(capture_cb), 0);
	zassert_equal(capture_calls, 1);
	zassert_equal(captured_type, SENSOR_TYPE_SPO2);
}

/* A full buffer whose oldest record is critical and whose next record has a
 * corrupt length. A critical write must drop a non-critical record to fit,
 * but the scan meets the corrupt one first. It used to take that record as
 * the victim: it moved read_offset by the corrupt length, took it off
 * bytes_used and accepted the write, losing the critical record from the
 * chain. Now nothing is dropped, the write is refused, and the next sync
 * sends the critical record and discards the corrupt one. */
ZTEST(data_buffer, test_drop_stops_at_corrupt_record_length)
{
	const struct flash_area *fa;
	data_buf_header_t hdr;
	uint8_t crit[] = {0xC1, 0xC2};
	uint8_t junk[16];
	/* Past any header size, so the full header can be written as well. */
	const uint32_t start = 64U;
	const uint32_t crit_total = 8U + sizeof(crit) + 2U;
	/* Full enough that a 12-byte critical write must drop something. */
	const uint32_t used = 44U * 1024U - 12U;

	memset(junk, 0x5A, sizeof(junk));
	zassert_equal(data_buffer_init(), 0);
	data_buffer_clear();
	zassert_equal(flash_area_open(FIXED_PARTITION_ID(data_buffer_partition),
				      &fa), 0);
	zassert_equal(flash_area_read(fa, 0, &hdr, sizeof(hdr)), 0);

	hdr.read_offset  = start;
	hdr.write_offset = start + crit_total + 8U + sizeof(junk) + 2U;
	hdr.record_count = 2U;
	hdr.bytes_used   = used;
	zassert_equal(flash_area_erase(fa, 0, fa->fa_size), 0);
	zassert_equal(flash_area_write(fa, 0, &hdr, sizeof(hdr)), 0);
	put_record(fa, start, SENSOR_TYPE_ECG, DATA_FLAG_CRITICAL, sizeof(crit),
		   crit, sizeof(crit));
	put_record(fa, start + crit_total, SENSOR_TYPE_HR, 0, 600U, junk,
		   sizeof(junk));
	flash_area_close(fa);

	zassert_equal(data_buffer_init(), 0);
	zassert_equal(data_buffer_get_record_count(), 2U);
	zassert_equal(data_buffer_get_bytes_used(), used);

	zassert_equal(data_buffer_write(SENSOR_TYPE_SPO2, DATA_FLAG_CRITICAL,
					crit, sizeof(crit)), -ENOBUFS);
	zassert_equal(data_buffer_get_record_count(), 2U);
	zassert_equal(data_buffer_get_bytes_used(), used);
	zassert_true(data_buffer_is_overflow());

	capture_calls = 0;
	zassert_equal(data_buffer_sync_start(capture_cb), -EIO);
	zassert_equal(capture_calls, 1);
	zassert_equal(captured_type, SENSOR_TYPE_ECG);
	zassert_equal(captured_flags, DATA_FLAG_CRITICAL);
	zassert_mem_equal(captured_data, crit, sizeof(crit));
	zassert_equal(data_buffer_get_record_count(), 0U);
}

/* ── overflow ─────────────────────────────────────────────────────── */

ZTEST(data_buffer, test_overflow_noncritical_sets_flag_and_enobufs)
{
	uint8_t payload[64];
	int rc;
	int writes = 0;

	memset(payload, 0x5A, sizeof(payload));
	zassert_equal(data_buffer_init(), 0);

	/* Fill the 44 KB partition: (8 hdr + 64 data + 2 crc) = 74 B/record. */
	do {
		rc = data_buffer_write(SENSOR_TYPE_ECG, 0, payload,
				       sizeof(payload));
		if (rc == 0) {
			writes++;
		}
		zassert_true(writes < 10000, "buffer never filled");
	} while (rc == 0);

	zassert_equal(rc, -ENOBUFS, "expected -ENOBUFS when full, got %d", rc);
	zassert_true(data_buffer_is_overflow(),
		     "overflow flag not set after ENOBUFS");
	zassert_true(writes > 400, "suspiciously few writes: %d", writes);

	data_buffer_clear();
	zassert_false(data_buffer_is_overflow());
	zassert_equal(data_buffer_get_record_count(), 0U);
}

/* ── clear ────────────────────────────────────────────────────────── */

ZTEST(data_buffer, test_clear_resets_state)
{
	uint8_t payload[] = {9, 9, 9};

	zassert_equal(data_buffer_init(), 0);
	zassert_equal(data_buffer_write(SENSOR_TYPE_SPO2, 0, payload,
					sizeof(payload)), 0);
	zassert_equal(data_buffer_get_record_count(), 1U);

	data_buffer_clear();
	zassert_equal(data_buffer_get_record_count(), 0U);
	zassert_equal(data_buffer_get_bytes_used(), 0U);
	zassert_false(data_buffer_is_overflow());
}
