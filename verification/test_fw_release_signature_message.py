"""eos_release.py signs the message the firmware verifies: the image's SHA-256."""

import contextlib
import hashlib
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "firmware", "build-system"))

with contextlib.redirect_stdout(io.StringIO()):
    import eos_release  # noqa: E402  (prints a warning if cryptography is absent)


class RecordingKey:
    """Stands in for Ed25519PrivateKey, so `cryptography` is not needed."""

    def sign(self, message):
        self.message = message
        return b"signature"


class SignedMessageTest(unittest.TestCase):
    def test_signed_message_is_the_sha256_digest(self):
        image = bytes(range(256)) * 8
        key = RecordingKey()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "fw.bin"
            path.write_bytes(image)
            with contextlib.redirect_stdout(io.StringIO()):
                signature = eos_release.sign_firmware(path, key)
        self.assertEqual(signature, b"signature")
        self.assertEqual(len(key.message), 32, "the device verifies a 32-byte digest")
        self.assertEqual(key.message, hashlib.sha256(image).digest())


if __name__ == "__main__":
    unittest.main()
