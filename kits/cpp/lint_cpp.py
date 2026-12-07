#!/usr/bin/env python3
# SPDX-License-Identifier: CC0-1.0
# Written in 2026 by the Interactive Visualization Lab at the University of
# Minnesota. To the extent possible under law, the authors have waived all
# copyright and related rights to this file (CC0 1.0; see LICENSE).
#
# Original Author(s) of this File:
#    Dan Keefe, 2026, University of Minnesota
#
# Provenance:
#    Generalized (2026) from OpenUp's cmake/run_cpplint.py and the filters
#    and --root logic of its cmake/Lint.cmake.
#
# lint_cpp.py -- the lab's C++ lint (CONVENTIONS.md, section 7) over the
# files given: clang-format 18.1.8 (--dry-run --Werror, the repository's
# .clang-format), cpplint with the lab's filters, and check_std_includes.py.
#
#   python3 tools/lab/cpp/lint_cpp.py --repo <root> --include-root <dir>
#           [--filter -category]... FILE...
#
# clang-format is $LAB_CLANG_FORMAT, else clang-format-18 or clang-format on
# PATH (`pip install clang-format==18.1.8`). Another 18.x is used with a
# warning, since releases disagree on a few constructs; any other version
# is an error. Exits 1 when any tool finds anything.

import argparse
import concurrent.futures
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PINNED = "18.1.8"

# cpplint categories the lab turns off, and why.
LAB_FILTERS = [
    # Lab projects include their own headers by path from the source root
    # in angle brackets (<project/module/file.h>). This cpplint takes every
    # such include for a C system header and demands it come first, the
    # opposite of Google style's order, which clang-format produces.
    # clang-format wins.
    "-build/include_order",
    # "Use CHECK_EQ instead of CHECK(a == b)" is advice about glog. Lab
    # tests use Catch2, whose CHECK(a == b) prints both sides already.
    "-readability/check",
    # "<chrono> is an unapproved C++11 header" is Google's internal policy.
    "-build/c++11",
]


def find_clang_format():
    """(path, warning or None), or (None, error)."""
    candidates = [os.environ.get("LAB_CLANG_FORMAT")] + [
        shutil.which(n) for n in ("clang-format-18", "clang-format")]
    for exe in candidates:
        if not exe:
            continue
        try:
            out = subprocess.run([exe, "--version"], capture_output=True,
                                 text=True).stdout
        except OSError:
            continue
        m = re.search(r"version (\d+)\.(\d+)\.(\d+)", out)
        if not m:
            continue
        version = "%s.%s.%s" % m.groups()
        if version == PINNED:
            return exe, None
        if m.group(1) == "18":
            return exe, ("clang-format %s is not the pinned %s; results may "
                         "differ from CI" % (version, PINNED))
    return None, ("clang-format %s not found (pip install "
                  "clang-format==%s, or set $LAB_CLANG_FORMAT)"
                  % (PINNED, PINNED))


def cpplint_root(repo, include_root):
    """cpplint's --root: the include root, relative to the TOPMOST
    directory holding .git, which is where cpplint measures from (a
    worktree nested in another checkout measures from the outer one)."""
    top = None
    d = os.path.abspath(include_root)
    while True:
        if any(os.path.exists(os.path.join(d, m))
               for m in (".git", ".hg", ".svn")):
            top = d
        parent = os.path.dirname(d)
        if parent == d:
            break
        d = parent
    if top is None:
        return os.path.abspath(include_root)
    rel = os.path.relpath(os.path.abspath(include_root), top)
    return "" if rel == "." else rel


def run_cpplint(files, root, filters, jobs):
    cpplint = os.path.join(HERE, "cpplint.py")
    size = max(1, min(25, len(files) // (4 * jobs) or 1))
    chunks = [files[i:i + size] for i in range(0, len(files), size)]

    def lint(chunk):
        args = [sys.executable, cpplint, "--filter=" + ",".join(filters)]
        if root:
            args.append("--root=" + root)
        return subprocess.run(args + chunk, capture_output=True, text=True)

    errors = 0
    with concurrent.futures.ThreadPoolExecutor(jobs) as pool:
        for result in pool.map(lint, chunks):
            for line in (result.stdout + result.stderr).splitlines():
                if ("DeprecationWarning" in line or "codecs.open(" in line
                        or "io.open(" in line or line.startswith("Done ")
                        or line.startswith("Total errors found")
                        or not line.strip()):
                    continue
                print(line)
                if re.search(r":\d+:\s", line):
                    errors += 1
    return errors


def main(argv):
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", default=".")
    parser.add_argument("--include-root", default="src")
    parser.add_argument("--filter", action="append", default=[])
    parser.add_argument("--jobs", type=int, default=min(4, os.cpu_count()
                                                           or 4))
    parser.add_argument("files", nargs="*")
    args = parser.parse_args(argv)
    if not args.files:
        return 0
    repo = os.path.abspath(args.repo)
    files = [os.path.relpath(os.path.abspath(f), repo) for f in args.files]
    os.chdir(repo)
    failed = False

    exe, message = find_clang_format()
    if exe is None:
        print("lint_cpp: " + message)
        failed = True
    else:
        if message:
            print("lint_cpp: warning: " + message)
        result = subprocess.run([exe, "--dry-run", "--Werror",
                                 "--style=file"] + files,
                                capture_output=True, text=True)
        if result.returncode != 0:
            print(result.stdout + result.stderr, end="")
            print("lint_cpp: clang-format would change files; run: %s -i %s"
                  % (os.path.basename(exe), " ".join(files)))
            failed = True

    root = cpplint_root(repo, os.path.join(repo, args.include_root))
    if run_cpplint(files, root, LAB_FILTERS + args.filter, args.jobs):
        failed = True

    result = subprocess.run([sys.executable,
                             os.path.join(HERE, "check_std_includes.py")]
                            + files, capture_output=True, text=True)
    if result.returncode != 0:
        print("\n".join(line for line in result.stdout.splitlines()
                        if not line.startswith("Total errors found")))
        failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
