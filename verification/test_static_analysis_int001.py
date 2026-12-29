#!/usr/bin/env python3
"""INT-001 must flag uint8_t multiplication, not uint8_t pointers."""

import os
import sys
import tempfile
import textwrap
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import static_analysis as sa


def _int001_lines(code):
    sa.ISSUES.clear()
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "int.c"
        p.write_text(textwrap.dedent(code), encoding="utf-8")
        sa.analyze_file(p)
    return [i["line"] for i in sa.ISSUES if i["rule"] == "INT-001"]


def test_uint8_pointer_declarations_and_casts_are_not_multiplications():
    # The first line is the signature in firmware/shared/ota/ota_manager.h.
    assert _int001_lines("""\
        int verify(const uint8_t *sig, const uint8_t *pub_key);
        void f(void *b) { uint8_t *p = (uint8_t *)b; uint8_t* q = (uint8_t*)b; }
    """) == []


def test_uint8_multiplication_still_flagged():
    assert _int001_lines("""\
        uint16_t g(uint8_t a, uint8_t b) { return (uint8_t)a * (uint8_t)b; }
        uint8_t h(uint8_t a, uint8_t b) { uint8_t r = a * (uint8_t)b; return r; }
    """) == [1, 2]


if __name__ == "__main__":
    test_uint8_pointer_declarations_and_casts_are_not_multiplications()
    test_uint8_multiplication_still_flagged()
    print("All tests passed.")
