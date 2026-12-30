#!/usr/bin/env python3
"""Unit tests for check_firmware_syntax.check_file brace and parenthesis counts.

Run: python3 -m unittest verification/test_check_firmware_syntax.py
"""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import check_firmware_syntax  # noqa: E402


def errors_for(source: str) -> list[str]:
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "sample.c"
        path.write_text(source, encoding="utf-8")
        issues = check_firmware_syntax.check_file(path)
    return [i["msg"] for i in issues if i["level"] == "ERROR"]


class BalanceCountTest(unittest.TestCase):
    def test_double_slash_inside_string_is_not_a_comment(self):
        # Same shape as UnityPrint("file://"); in the vendored unity.c.
        src = 'void f(void)\n{\n    print("file://");\n}\n'
        self.assertEqual(errors_for(src), [])

    def test_brace_after_url_string_is_counted(self):
        src = 'void f(void) { print("http://x"); }\n'
        self.assertEqual(errors_for(src), [])

    def test_bracket_char_literals_are_not_counted(self):
        src = "void f(void)\n{\n    putchar('(');\n    putchar('{');\n}\n"
        self.assertEqual(errors_for(src), [])

    def test_escaped_quote_inside_string(self):
        src = 'void f(void)\n{\n    print("\\"(");\n}\n'
        self.assertEqual(errors_for(src), [])

    def test_quote_char_literal_before_comment_with_quote(self):
        src = 'void f(int c)\n{\n    if (c == \'"\') { // opening "quote\n        g();\n    }\n}\n'
        self.assertEqual(errors_for(src), [])

    def test_quote_char_literal_then_string_with_bracket(self):
        src = 'void f(void)\n{\n    g(\'"\'); h("(");\n}\n'
        self.assertEqual(errors_for(src), [])

    def test_multi_character_constant_with_bracket_is_not_counted(self):
        # Firmware magic numbers are often multi-character constants.
        src = "void f(void)\n{\n    uint32_t m = '(BC';\n}\n"
        self.assertEqual(errors_for(src), [])

    def test_string_continued_with_backslash_newline(self):
        # The literal spans two physical lines; the ')' belongs to it, not to code.
        src = 'void f(void)\n{\n    print("a\\\n)b");\n}\n'
        self.assertEqual(errors_for(src), [])

    def test_imbalance_after_a_continued_string_is_still_reported(self):
        # Joining lines must not swallow a genuine unbalanced bracket.
        src = 'void f(void)\n{\n    print("a\\\nb"); g((;\n}\n'
        self.assertTrue(any('parenthes' in m for m in errors_for(src)))

    def test_real_imbalance_is_still_reported(self):
        src = 'void f(void)\n{\n    g((1);\n}\n'
        self.assertEqual(errors_for(src), ["Unbalanced parentheses: net count = +1"])

    def test_code_after_string_and_before_comment(self):
        src = 'void f(void)\n{\n    g("a"); // (note\n}\n'
        self.assertEqual(errors_for(src), [])

    def test_bracket_in_single_line_block_comment(self):
        src = 'void f(void)\n{\n    g(); /* step 1) init */\n}\n'
        self.assertEqual(errors_for(src), [])

    def test_brackets_in_multi_line_block_comment(self):
        src = '/*\n * Returns: 1) ok  2) busy {\n */\nvoid f(void) { }\n'
        self.assertEqual(errors_for(src), [])

    def test_imbalance_next_to_block_comment_is_still_reported(self):
        src = 'void f(void)\n{\n    /* x */ g((1);\n}\n'
        self.assertEqual(errors_for(src), ["Unbalanced parentheses: net count = +1"])

    def test_comment_opener_inside_string_or_line_comment(self):
        # "/*" in a literal or after // starts no comment, so g( ... ) still balances.
        src = 'void f(void)\n{\n    g("/*"); // see /* (\n    h();\n}\n'
        self.assertEqual(errors_for(src), [])


class UnsafeCallTest(unittest.TestCase):
    """The strcpy/sprintf/gets rule reports calls, not mentions."""

    def issues_for(self, source):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sample.c"
            path.write_text(source, encoding="utf-8")
            return [(i["level"], i["line"], i["msg"])
                    for i in check_firmware_syntax.check_file(path)]

    def test_mentions_in_comments_and_strings_are_not_calls(self):
        for src in ('// gets() is banned; read with fgets()\n',
                    '/* Callers must not use gets() here. */\n',
                    '/*\n   Never strcpy() or sprintf() into buf;\n   gets() too.\n*/\n',
                    'void f(void) { log("gets() and strcpy( are banned"); }\n'):
            with self.subTest(src=src):
                self.assertEqual(self.issues_for(src), [])

    def test_real_calls_still_reported_on_their_line(self):
        src = ('/* reads a line */\n'
               'void f(char *buf, const char *s)\n'
               '{\n'
               '    gets(buf);\n'
               '    strcpy(buf, s);\n'
               '}\n')
        self.assertEqual(self.issues_for(src), [
            ("ERROR", 4, "gets() is unsafe — use fgets()"),
            ("WARN", 5, "Use strncpy instead of strcpy (buffer overflow risk)"),
        ])


if __name__ == "__main__":
    unittest.main()
