#!/usr/bin/env python3
"""Tests for verification/static_analysis.py."""

import os
import sys
import tempfile
import textwrap

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import static_analysis as sa


def _reset_globals():
    sa.ISSUES.clear()
    sa.PASS_COUNT = 0
    sa.WARN_COUNT = 0
    sa.ERROR_COUNT = 0


def _write_c(tmp, name, code):
    from pathlib import Path
    p = Path(tmp) / name
    p.write_text(textwrap.dedent(code), encoding="utf-8")
    return p


def test_pointer_deref_line_not_skipped():
    """A line like ``*dst = strcpy(...)`` starts with '*' after stripping.

    Before the fix ``stripped.startswith('*')`` treated it as a block-
    comment continuation and skipped the whole line, so the unsafe
    ``strcpy`` was never flagged.
    """
    _reset_globals()
    with tempfile.TemporaryDirectory() as tmp:
        # *dst = ... is a pointer dereference, not a comment.
        # strcpy on that line must still trigger BUF-001.
        p = _write_c(tmp, "deref.c", """\
            void copy(char *dst, const char *src) {
            *dst = strcpy(dst, src);
            }
        """)
        sa.analyze_file(p)
    strcpy_issues = [i for i in sa.ISSUES if i["rule"] == "BUF-001"]
    assert len(strcpy_issues) >= 1, (
        "strcpy on a pointer-dereference line ('*dst = strcpy(...)') must "
        f"be flagged as BUF-001; got issues: {sa.ISSUES}"
    )


def test_block_comment_still_skipped():
    """Block-comment continuation lines (' * ...') must still be skipped."""
    _reset_globals()
    with tempfile.TemporaryDirectory() as tmp:
        p = _write_c(tmp, "comment.c", """\
            /*
             * strcpy is mentioned here but should not be flagged
             */
            void f(void) {}
        """)
        sa.analyze_file(p)
    strcpy_issues = [i for i in sa.ISSUES if i["rule"] == "BUF-001"]
    assert len(strcpy_issues) == 0, (
        "strcpy inside a block comment must not be flagged; "
        f"got: {strcpy_issues}"
    )


if __name__ == "__main__":
    test_pointer_deref_line_not_skipped()
    print("test_pointer_deref_line_not_skipped PASSED")
    test_block_comment_still_skipped()
    print("test_block_comment_still_skipped PASSED")
    print("All tests passed.")
