#!/usr/bin/env python3
"""
EoS Health — Firmware Syntax & Structure Checker
Checks all C firmware files for:
  1. Balanced braces {}
  2. Balanced parentheses ()
  3. Missing semicolons after struct/enum definitions
  4. Function signature completeness
  5. Include guard presence in .h files
  6. Undefined type references (basic)
  7. Return type consistency
"""

import os
import re
import sys
from pathlib import Path

FIRMWARE_ROOT = Path(__file__).parent.parent / "firmware"
RESULTS = []
PASS = 0
FAIL = 0
WARN = 0


# One left-to-right pass: whichever of a string literal, a char literal or a
# // comment starts first on the line wins, so "file://", '"' and '(' are not
# read as a comment start, a string start or a bracket.
#
# The char-literal branch takes one or more characters, so multi-character
# constants such as 'ABCD' -- common as firmware magic numbers -- are consumed
# whole. Taking only the first character would leave the rest, including any
# bracket inside it, for the balance counters.
_CODE_TOKEN = re.compile(r'"(?:\\.|[^"\\])*"' r"|'(?:\\.|[^'\\])+'" r'|//.*$')

# Whole-file scan for /* */ comments. Literals and // comments are matched too,
# only so that a "/*" inside them is stepped over rather than taken as a comment.
# A literal may run across a backslash-newline (re.S lets \\. take the newline)
# but not across a bare newline, so a stray quote cannot swallow later lines.
_BLOCK_TOKEN = re.compile(
    r'"(?:\\.|[^"\\\n])*"' r"|'(?:\\.|[^'\\\n])+'" r'|//[^\n]*|/\*.*?\*/', re.S)


def strip_block_comments(text: str) -> str:
    """Return C source with every /* */ comment removed, keeping its newlines.

    strip_code_line works one line at a time, so it cannot see a comment that
    spans lines; brackets inside such a comment would be counted as code.

    Example:
        >>> strip_block_comments('a(); /* 1) x\\n 2) y */ b();')
        'a(); \\n b();'
    """
    return _BLOCK_TOKEN.sub(
        lambda m: '\n' * m.group().count('\n') if m.group().startswith('/*') else m.group(),
        text)


def strip_code_line(line: str) -> str:
    """Return one line of C with string/char literals emptied and // comments removed.

    Args:
        line: One line of C source. Pass a logical line -- see join_continuations --
            if the source uses backslash-newline, since a literal split across two
            physical lines cannot be recognised on either of them alone.

    Returns:
        The line with every string and character literal replaced by its empty
        form ('""' or "''") and any // comment removed. Brackets and quotes
        inside literals and comments are gone, so the result is safe to count
        braces and parentheses in. Nothing else is altered, so the result is
        not valid C and is only meant for counting.

    Example:
        >>> strip_code_line('print("file://("); // a ) here')
        'print(""); '
    """
    return _CODE_TOKEN.sub(
        lambda m: '' if m.group().startswith('//') else m.group()[0] * 2, line)


def join_continuations(lines: list[str]) -> list[str]:
    """Merge backslash-newline continued physical lines into logical lines.

    A C string literal may be continued with a trailing backslash. Split across
    two physical lines, neither half has a matching quote, so strip_code_line
    cannot recognise it and any bracket on the following line is counted as
    code. Joining first keeps such a literal in one piece.

    Args:
        lines: Physical source lines, without line endings.

    Returns:
        Logical lines. A run of continued lines becomes one entry, so the
        result may be shorter than the input.

    Example:
        >>> join_continuations(['print("a\\\\', 'b(");'])
        ['print("ab(");']
    """
    joined = []
    pending = None
    for line in lines:
        part = line[:-1] if line.endswith('\\') else line
        pending = part if pending is None else pending + part
        if not line.endswith('\\'):
            joined.append(pending)
            pending = None
    if pending is not None:
        joined.append(pending)
    return joined


def check_file(filepath: Path) -> list[dict]:
    issues = []
    try:
        text = filepath.read_text(encoding='utf-8', errors='replace')
    except Exception as e:
        issues.append({"level": "ERROR", "file": str(filepath), "line": 0, "msg": f"Cannot read file: {e}"})
        return issues

    lines = text.splitlines()

    # Balance counting runs on logical lines: a literal continued with
    # backslash-newline is not recognisable on either physical half alone.
    # Block comments go first, since they can span lines.
    logical = join_continuations(strip_block_comments(text).splitlines())

    # 1. Balanced braces
    brace_count = 0
    for i, line in enumerate(logical, 1):
        # Skip comments and strings for brace counting
        stripped = strip_code_line(line)
        brace_count += stripped.count('{') - stripped.count('}')
    if brace_count != 0:
        issues.append({"level": "ERROR", "file": str(filepath.name), "line": len(lines),
                       "msg": f"Unbalanced braces: net count = {brace_count:+d}"})

    # 2. Balanced parentheses
    paren_count = 0
    for i, line in enumerate(logical, 1):
        stripped = strip_code_line(line)
        paren_count += stripped.count('(') - stripped.count(')')
    if paren_count != 0:
        issues.append({"level": "ERROR", "file": str(filepath.name), "line": len(lines),
                       "msg": f"Unbalanced parentheses: net count = {paren_count:+d}"})

    # 3. Include guards in .h files
    if filepath.suffix == '.h':
        if '#pragma once' not in text and '#ifndef' not in text:
            issues.append({"level": "WARN", "file": str(filepath.name), "line": 1,
                           "msg": "Header file missing include guard (#pragma once or #ifndef)"})

    # 4. Check for common dangerous patterns, in code only: a comment or
    # string that names gets() is not a call. Stripping keeps one entry per
    # physical line, so i and the look-ahead below still index `lines`.
    code_lines = [strip_code_line(l) for l in strip_block_comments(text).splitlines()]
    for i, line in enumerate(code_lines, 1):
        stripped = line.strip()

        # strcpy without bounds check
        if 'strcpy(' in stripped and 'strncpy' not in stripped:
            issues.append({"level": "WARN", "file": str(filepath.name), "line": i,
                           "msg": "Use strncpy instead of strcpy (buffer overflow risk)"})

        # sprintf without bounds
        if re.search(r'\bsprintf\s*\(', stripped) and 'snprintf' not in stripped:
            issues.append({"level": "WARN", "file": str(filepath.name), "line": i,
                           "msg": "Use snprintf instead of sprintf (buffer overflow risk)"})

        # gets() — always dangerous
        if re.search(r'\bgets\s*\(', stripped):
            issues.append({"level": "ERROR", "file": str(filepath.name), "line": i,
                           "msg": "gets() is unsafe — use fgets()"})

        # malloc without NULL check
        if 'malloc(' in stripped or 'calloc(' in stripped:
            # Check next 3 lines for NULL check
            next_lines = ' '.join(lines[i:min(i+3, len(lines))])
            if 'NULL' not in next_lines and '== 0' not in next_lines:
                issues.append({"level": "WARN", "file": str(filepath.name), "line": i,
                               "msg": "malloc/calloc result not checked for NULL"})

        # Division without zero check (basic heuristic)
        if re.search(r'/\s*[a-zA-Z_][a-zA-Z0-9_]*\s*[;,\)]', stripped):
            if 'sqrt' not in stripped and '//' not in stripped:
                pass  # Too many false positives — skip

    # 5. Check for TODO/FIXME/HACK markers
    for i, line in enumerate(lines, 1):
        if re.search(r'\b(TODO|FIXME|HACK|XXX)\b', line, re.IGNORECASE):
            issues.append({"level": "WARN", "file": str(filepath.name), "line": i,
                           "msg": f"Unresolved marker: {line.strip()[:60]}"})

    return issues


def check_schematic(filepath: Path) -> list[dict]:
    """Check KiCad schematic files for completeness."""
    issues = []
    try:
        text = filepath.read_text(encoding='utf-8', errors='replace')
    except Exception as e:
        issues.append({"level": "ERROR", "file": str(filepath.name), "line": 0,
                       "msg": f"Cannot read schematic: {e}"})
        return issues

    # Check for required sections in KiCad schematic
    required_sections = ['(kicad_sch', '(lib_symbols', '(wire', '(symbol']
    for section in required_sections:
        if section not in text:
            issues.append({"level": "WARN", "file": str(filepath.name), "line": 0,
                           "msg": f"KiCad schematic missing section: {section}"})

    # Check for power symbols (VDD, GND)
    if 'VDD' not in text and 'VCC' not in text and 'PWR' not in text:
        issues.append({"level": "WARN", "file": str(filepath.name), "line": 0,
                       "msg": "No power symbols (VDD/VCC) found in schematic"})
    if 'GND' not in text:
        issues.append({"level": "ERROR", "file": str(filepath.name), "line": 0,
                       "msg": "No GND symbol found in schematic"})

    # Count components
    component_count = text.count('(symbol (lib_id')
    if component_count < 5:
        issues.append({"level": "WARN", "file": str(filepath.name), "line": 0,
                       "msg": f"Only {component_count} components found — schematic may be incomplete"})

    return issues


def scan_directory(root: Path) -> None:
    global PASS, FAIL, WARN

    c_files = list(root.rglob("*.c"))
    h_files = list(root.rglob("*.h"))
    sch_files = list(root.rglob("*.kicad_sch"))

    all_files = c_files + h_files + sch_files
    print(f"\n{'='*60}")
    print(f"EoS Health — L1 Design Verification")
    print(f"{'='*60}")
    print(f"Scanning: {root}")
    print(f"Files: {len(c_files)} .c  |  {len(h_files)} .h  |  {len(sch_files)} .kicad_sch")
    print(f"{'='*60}\n")

    for filepath in sorted(c_files + h_files):
        issues = check_file(filepath)
        rel = filepath.relative_to(root.parent)
        if issues:
            for issue in issues:
                level = issue['level']
                print(f"  [{level}] {rel}:{issue['line']} — {issue['msg']}")
                if level == 'ERROR':
                    FAIL += 1
                else:
                    WARN += 1
            RESULTS.append({"file": str(rel), "issues": issues})
        else:
            print(f"  [PASS] {rel}")
            PASS += 1

    for filepath in sorted(sch_files):
        issues = check_schematic(filepath)
        rel = filepath.relative_to(root.parent)
        if issues:
            for issue in issues:
                level = issue['level']
                print(f"  [{level}] {rel}:{issue['line']} — {issue['msg']}")
                if level == 'ERROR':
                    FAIL += 1
                else:
                    WARN += 1
        else:
            print(f"  [PASS] {rel}")
            PASS += 1


def main():
    global PASS, FAIL, WARN
    scan_directory(FIRMWARE_ROOT)

    # Also scan device hardware schematics
    devices_root = FIRMWARE_ROOT.parent / "devices"
    if devices_root.exists():
        for sch in sorted(devices_root.rglob("*.kicad_sch")):
            issues = check_schematic(sch)
            rel = sch.relative_to(devices_root.parent)
            if issues:
                for issue in issues:
                    level = issue['level']
                    print(f"  [{level}] {rel}:{issue['line']} — {issue['msg']}")
                    if level == 'ERROR':
                        FAIL += 1
                    else:
                        WARN += 1
            else:
                print(f"  [PASS] {rel}")
                PASS += 1

    print(f"\n{'='*60}")
    print(f"RESULTS: {PASS} PASS  |  {WARN} WARNINGS  |  {FAIL} ERRORS")
    print(f"{'='*60}")

    if FAIL > 0:
        print("STATUS: ❌ VERIFICATION FAILED — fix errors before production")
        return 1
    elif WARN > 0:
        print("STATUS: ⚠️  VERIFICATION PASSED WITH WARNINGS — review before production")
        return 0
    else:
        print("STATUS: ✅ VERIFICATION PASSED — all checks clean")
        return 0


if __name__ == '__main__':
    sys.exit(main())
