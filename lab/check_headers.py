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
# The check cannot tell whether the names are true; it makes sure the
# block is there to fill in. Run by lab_check.py on staged or changed
# files, so a repository whose older files have no header is held to the
# rule only for the files it touches.
#
#   python3 tools/lab/check_headers.py FILE...

import re
import sys

HEAD_LINES = 60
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
    missing = []
    if not COPYRIGHT.search(text):
        missing.append("a copyright or license line")
    if not AUTHORS.search(text):
        missing.append('the "Original Author(s) of this File:" block')
    if not missing:
        return []
    return [(1, "file header lacks %s (CONVENTIONS.md, section 3)"
             % " and ".join(missing))]


def main(argv):
    errors = 0
    for path in argv:
        for line, message in check_file(path):
            print("%s:%d: %s" % (path, line, message))
            errors += 1
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
