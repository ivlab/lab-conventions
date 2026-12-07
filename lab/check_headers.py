#!/usr/bin/env python3
# SPDX-License-Identifier: CC0-1.0
# Written in 2026 by the Interactive Visualization Lab at the University of
# Minnesota. To the extent possible under law, the authors have waived all
# copyright and related rights to this file (CC0 1.0; see LICENSE).
#
# Original Author(s) of this File:
#    Dan Keefe, 2026, University of Minnesota
#
# check_headers.py -- every source file begins with a copyright or license
# header and the lab's attribution block (CONVENTIONS.md, section 3):
#
#    Original Author(s) of this File:
#       <Name>, <year>, <institution>
#
# Both must appear in the file's first 60 lines, in any comment syntax.
# A file with fewer than MIN_CODE_LINES lines of code (not blank, not
# comment) needs neither. The check cannot tell whether the names are
# true; it makes sure the block is there to fill in. lab_check.py runs it
# on the files a change adds, so a repository whose older files have no
# header is held to the rule only for new ones.
#
#   python3 tools/lab/check_headers.py FILE...

import os
import re
import sys

HEAD_LINES = 60
MIN_CODE_LINES = 15


def code_lines(lines, ext):
    """How many lines are code: not blank, not only a comment. Comments
    are `#` lines in Python and shell, `//` lines and `/* ... */` blocks
    in the C family; a docstring counts as code."""
    hash_comments = ext in (".py", ".sh", ".cmake")
    count, in_block = 0, False
    for line in lines:
        s = line.strip()
        if in_block:
            if "*/" in s:
                in_block = False
                s = s.split("*/", 1)[1].strip()
            else:
                continue
        if not s:
            continue
        if hash_comments:
            if not s.startswith("#"):
                count += 1
            continue
        if s.startswith("//"):
            continue
        if s.startswith("/*"):
            rest = s[2:]
            if "*/" not in rest:
                in_block = True
                continue
            if not rest.split("*/", 1)[1].strip():
                continue
        count += 1
    return count
COPYRIGHT = re.compile(r"copyright", re.IGNORECASE)
AUTHORS = re.compile(r"Original Author\(s\) of this File")


def check_file(path):
    """A list of (line, message) for one file; empty when it passes."""
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            head = [next(f, "") for _ in range(HEAD_LINES)]
    except OSError as e:
        return [(1, "cannot read: %s" % e)]
    text = "".join(head)
    with open(path, encoding="utf-8", errors="replace") as f:
        lines = f.readlines()
    if code_lines(lines, os.path.splitext(path)[1].lower()) < MIN_CODE_LINES:
        return []
    missing = []
    if not COPYRIGHT.search(text):
        missing.append("a copyright or license line")
    if not AUTHORS.search(text):
        missing.append('the "Original Author(s) of this File:" block')
    if not missing:
        return []
    return [(1, "file header lacks %s (CONVENTIONS.md, section 3; files "
             "under %d lines of code are exempt)"
             % (" and ".join(missing), MIN_CODE_LINES))]


def main(argv):
    errors = 0
    for path in argv:
        for line, message in check_file(path):
            print("%s:%d: %s" % (path, line, message))
            errors += 1
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
