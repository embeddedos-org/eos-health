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


def _rules_for(name, code):
    _reset_globals()
    with tempfile.TemporaryDirectory() as tmp:
        sa.analyze_file(_write_c(tmp, name, code))
    return [i["rule"] for i in sa.ISSUES]


def test_not_guard_with_space_counts_as_null_check():
    """``if (!p)`` after malloc is a NULL check, like ``if(!p)``."""
    rules = _rules_for("malloc.c", """\
        void f(void)
        {
            char *p = malloc(8);
            if (!p) return;
            p[0] = 0;
        }
    """)
    assert "NULL-001" not in rules, rules


def test_not_guard_counts_as_zero_check():
    """``if (!rr_sum)`` before dividing is a zero check, like ``if (rr_sum == 0)``."""
    for guard in ("if (!rr_sum) return 0;", "if(!rr_sum) return 0;"):
        rules = _rules_for("div.c", f"""\
            float f(float rr_sum)
            {{
                {guard}
                return 60.0f / rr_sum;
            }}
        """)
        assert "DIV-001" not in rules, (guard, rules)


def test_unguarded_malloc_and_division_still_flagged():
    rules = _rules_for("bad.c", """\
        float f(float rr_sum)
        {
            char *p = malloc(8);
            p[0] = 0;
            return 60.0f / rr_sum;
        }
    """)
    assert "NULL-001" in rules and "DIV-001" in rules, rules


def test_multiline_block_comment_text_not_flagged():
    """Text on a /* line, or a body line without a leading '* ', is comment.

    Only same-line /* */ comments were removed, so these reached BUF-001 and
    BUF-004, which are ERRORs and fail the L1 run.
    """
    issues = _issues_for("opening.c", """\
        /* Never call strcpy(dst, src) here:
         * it overflows.
         */
        /*
           Do not use gets() or strcpy() either.
        */
        void f(void) {}
    """)
    assert issues == [], issues
    assert sa.ERROR_COUNT == 0


def test_call_after_multiline_comment_still_flagged_on_its_line():
    issues = _issues_for("after.c", """\
        /* copies a name
           into dst */
        void f(char *dst, const char *src) {
            strcpy(dst, src);
        }
    """)
    assert issues == [("BUF-001", 4)], issues


def _issues_for(name, code):
    _reset_globals()
    with tempfile.TemporaryDirectory() as tmp:
        sa.analyze_file(_write_c(tmp, name, code))
    return [(i["rule"], i["line"]) for i in sa.ISSUES]


if __name__ == "__main__":
    test_pointer_deref_line_not_skipped()
    print("test_pointer_deref_line_not_skipped PASSED")
    test_block_comment_still_skipped()
    print("test_block_comment_still_skipped PASSED")
    test_not_guard_with_space_counts_as_null_check()
    print("test_not_guard_with_space_counts_as_null_check PASSED")
    test_not_guard_counts_as_zero_check()
    print("test_not_guard_counts_as_zero_check PASSED")
    test_unguarded_malloc_and_division_still_flagged()
    print("test_unguarded_malloc_and_division_still_flagged PASSED")
    test_multiline_block_comment_text_not_flagged()
    print("test_multiline_block_comment_text_not_flagged PASSED")
    test_call_after_multiline_comment_still_flagged_on_its_line()
    print("test_call_after_multiline_comment_still_flagged_on_its_line PASSED")
    print("All tests passed.")
