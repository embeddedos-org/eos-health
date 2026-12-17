"""Tests for eos_release.py (run: python3 -m unittest discover -s firmware/build-system)."""

from __future__ import annotations

import contextlib
import io
import os
import struct
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

with contextlib.redirect_stdout(io.StringIO()):
    import eos_release  # noqa: E402  (prints a warning if cryptography is absent)


def header_for(size, version="1.2.3"):
    """Run add_mcuboot_header on `size` bytes of 0xAA; return (header, payload)."""
    with tempfile.TemporaryDirectory() as tmp:
        fw = Path(tmp) / "fw.bin"
        fw.write_bytes(b"\xAA" * size)
        with contextlib.redirect_stdout(io.StringIO()):
            out = eos_release.add_mcuboot_header(fw, version, 0x72000)
        data = out.read_bytes()
    return data[:eos_release.IMG_HDR_SIZE], data[eos_release.IMG_HDR_SIZE:]


class McubootHeaderTest(unittest.TestCase):
    def test_field_offsets_match_image_header(self):
        hdr, payload = header_for(100)
        self.assertEqual(len(hdr), 32)
        self.assertEqual(payload, b"\xAA" * 100)
        magic, load_addr, hdr_size, tlv_size, img_size, flags = struct.unpack_from(
            "<IIHHII", hdr, 0
        )
        self.assertEqual(magic, eos_release.MCUBOOT_MAGIC)
        self.assertEqual(load_addr, 0)
        self.assertEqual(hdr_size, 32)
        self.assertEqual(tlv_size, 0)
        self.assertEqual(img_size, 100)
        self.assertEqual(flags, 0)

    def test_version_fields(self):
        hdr, _ = header_for(16, version="2.7.300")
        major, minor, revision = struct.unpack_from("<BBH", hdr, 20)
        self.assertEqual((major, minor, revision), (2, 7, 300))

    def test_image_over_64k(self):
        # A release slot is up to 0x72000 bytes; img_size must not be limited to 16 bits.
        hdr, payload = header_for(70000)
        self.assertEqual(struct.unpack_from("<I", hdr, 12)[0], 70000)
        self.assertEqual(len(payload), 70000)


class McubootSlotSizeTest(unittest.TestCase):
    SLOT = 0x38000  # health-ring / health-lab base tier

    def run_header(self, size):
        with tempfile.TemporaryDirectory() as tmp:
            fw = Path(tmp) / "fw.bin"
            fw.write_bytes(b"\xAA" * size)
            with contextlib.redirect_stdout(io.StringIO()):
                out = eos_release.add_mcuboot_header(fw, "1.0.0", self.SLOT)
            written = sorted(p.name for p in Path(tmp).iterdir())
        return out, written

    def test_image_larger_than_slot_is_refused(self):
        out, written = self.run_header(0x40000)
        self.assertIsNone(out)
        self.assertEqual(written, ["fw.bin"])

    def test_image_that_exactly_fills_slot_is_accepted(self):
        out, written = self.run_header(self.SLOT - eos_release.IMG_HDR_SIZE)
        self.assertIsNotNone(out)
        self.assertIn("fw.mcuboot.bin", written)

    def test_one_byte_over_is_refused(self):
        out, _ = self.run_header(self.SLOT - eos_release.IMG_HDR_SIZE + 1)
        self.assertIsNone(out)


class BinarySearchSkipsHeaderedImageTest(unittest.TestCase):
    """A previous run leaves <name>.mcuboot.bin next to the raw image; the
    fallback search must never pick it, or the image gets a second header."""

    @staticmethod
    def headered_first_glob(path, pattern, _real_glob=Path.glob):
        # Directory order is unspecified (unsorted on Linux): list the stale
        # headered image first so the outcome does not depend on the OS.
        return sorted(_real_glob(path, pattern),
                      key=lambda p: not p.name.endswith(".mcuboot.bin"))

    def make_build_dir(self, tmp):
        build_path = Path(tmp) / "health-ring" / "default"
        build_path.mkdir(parents=True)
        (build_path / "zephyr.bin").write_bytes(b"\xAA" * 16)
        (build_path / "zephyr.mcuboot.bin").write_bytes(b"\xBB" * 48)
        return build_path

    def test_build_fallback_picks_raw_image(self):
        ok = unittest.mock.Mock(returncode=0, stderr="")
        with tempfile.TemporaryDirectory() as tmp:
            self.make_build_dir(tmp)
            with unittest.mock.patch.object(eos_release, "BUILD_DIR", Path(tmp)), \
                 unittest.mock.patch.object(eos_release.subprocess, "run", return_value=ok), \
                 unittest.mock.patch.object(Path, "glob", self.headered_first_glob), \
                 contextlib.redirect_stdout(io.StringIO()):
                bin_path = eos_release.build_firmware("health-ring", "default", "1.0.0")
        self.assertEqual(bin_path.name, "zephyr.bin")

    def test_no_build_picks_raw_image(self):
        argv = ["eos_release.py", "--device", "health-ring", "--version", "1.0.0", "--no-build"]
        with tempfile.TemporaryDirectory() as tmp:
            self.make_build_dir(tmp)
            # Refuse the header so main() stops right after choosing the binary.
            header = unittest.mock.Mock(return_value=None)
            with unittest.mock.patch.object(eos_release, "BUILD_DIR", Path(tmp)), \
                 unittest.mock.patch.object(eos_release, "RELEASE_DIR", Path(tmp) / "release"), \
                 unittest.mock.patch.object(eos_release, "load_or_generate_signing_key", return_value=None), \
                 unittest.mock.patch.object(eos_release, "add_mcuboot_header", header), \
                 unittest.mock.patch.object(Path, "glob", self.headered_first_glob), \
                 unittest.mock.patch.object(sys, "argv", argv), \
                 contextlib.redirect_stdout(io.StringIO()), \
                 self.assertRaises(SystemExit):
                eos_release.main()
        self.assertEqual(header.call_args[0][0].name, "zephyr.bin")


class PartialReleaseTest(unittest.TestCase):
    """--all with some targets missing must not report success."""

    def run_all_with_one_binary(self, tmp):
        (Path(tmp) / "health-ring" / "base").mkdir(parents=True)
        (Path(tmp) / "health-ring" / "base" / "zephyr.bin").write_bytes(b"\xAA" * 16)
        argv = ["eos_release.py", "--all", "--version", "1.0.0", "--no-build"]
        out = io.StringIO()
        with unittest.mock.patch.object(eos_release, "BUILD_DIR", Path(tmp)), \
             unittest.mock.patch.object(eos_release, "RELEASE_DIR", Path(tmp) / "release"), \
             unittest.mock.patch.object(eos_release, "load_or_generate_signing_key", return_value=None), \
             unittest.mock.patch.object(sys, "argv", argv), \
             contextlib.redirect_stdout(out), \
             self.assertRaises(SystemExit) as exit_info:
            eos_release.main()
        return exit_info.exception.code, out.getvalue()

    def test_skipped_targets_exit_non_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, out = self.run_all_with_one_binary(tmp)
            notes = Path(tmp) / "release" / "1.0.0" / "RELEASE_NOTES.md"
            self.assertTrue(notes.exists(), "the package that was built still gets notes")
        self.assertEqual(code, 1)
        self.assertIn("[ERROR] 5 target(s) produced no package", out)
        self.assertIn("health-key-ultra/default", out)

    def test_every_target_built_exits_zero(self):
        argv = ["eos_release.py", "--device", "health-ring", "--tier", "base",
                "--version", "1.0.0", "--no-build"]
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "health-ring" / "base").mkdir(parents=True)
            (Path(tmp) / "health-ring" / "base" / "zephyr.bin").write_bytes(b"\xAA" * 16)
            with unittest.mock.patch.object(eos_release, "BUILD_DIR", Path(tmp)), \
                 unittest.mock.patch.object(eos_release, "RELEASE_DIR", Path(tmp) / "release"), \
                 unittest.mock.patch.object(eos_release, "load_or_generate_signing_key", return_value=None), \
                 unittest.mock.patch.object(sys, "argv", argv), \
                 contextlib.redirect_stdout(io.StringIO()):
                eos_release.main()  # returns normally: no SystemExit


class ReleaseNotesTest(unittest.TestCase):
    def test_notes_written_as_utf8(self):
        # The notes contain SpO₂; on a non-UTF-8 locale (cp1252 on Windows) a
        # locale-encoded write raised UnicodeEncodeError and left no notes.
        pkg = {"device": "health-ring", "tier": "ultra", "sha256": "ab" * 32, "size": 1234}
        with tempfile.TemporaryDirectory() as tmp, \
             unittest.mock.patch.object(eos_release, "RELEASE_DIR", Path(tmp)):
            (Path(tmp) / "2.3.4").mkdir()
            with contextlib.redirect_stdout(io.StringIO()):
                eos_release.write_release_notes("2.3.4", [pkg])
            text = (Path(tmp) / "2.3.4" / "RELEASE_NOTES.md").read_text(encoding="utf-8")
        self.assertIn("# EoS Health Firmware Release 2.3.4", text)
        self.assertIn("SpO₂", text)
        self.assertIn("| health-ring | ultra |", text)

    def test_changelog_names_this_release(self):
        with tempfile.TemporaryDirectory() as tmp, \
             unittest.mock.patch.object(eos_release, "RELEASE_DIR", Path(tmp)):
            (Path(tmp) / "2.3.4").mkdir()
            with contextlib.redirect_stdout(io.StringIO()):
                eos_release.write_release_notes("2.3.4", [])
            text = (Path(tmp) / "2.3.4" / "RELEASE_NOTES.md").read_text(encoding="utf-8")
        self.assertIn("- Production release v2.3.4\n", text)
        self.assertNotIn("v1.0.0", text)


if __name__ == "__main__":
    unittest.main()
