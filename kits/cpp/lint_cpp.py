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
#           [--filter -category]... [--added-lines JSON] FILE...
#
# cpplint's --root, which sets the header guard it expects, is chosen per
# file: the nearest folder above it named `include`, else `src`, else
# --include-root. So a repository with one include root per library
# (core/include, libs/foo/include) needs no setting, and one with a single
# src/ gets src/ as before.
#
# --added-lines names a JSON file {path: [line, ...] or null}, as lab_check
# writes for --staged and --changed: cpplint and the includes check then
# report only those lines (null: a new file, or one whose change removes
# an #include, every line), so touching an old file does not bring back
# its old findings. clang-format still reads
# whole files, since a formatting fix is mechanical (`clang-format -i`).
#
# clang-format is $LAB_CLANG_FORMAT, else clang-format-18 or clang-format on
# PATH (`pip install clang-format==18.1.8`). Another 18.x is used with a
# warning, since releases disagree on a few constructs; any other version
# is an error. Exits 1 when any tool finds anything.

import argparse
import concurrent.futures
import json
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


def file_root(repo, path, fallback):
    """The include root for one file: the nearest ancestor folder named
    `include`, else `src`, else `fallback` (all relative to repo)."""
    parts = path.replace(os.sep, "/").split("/")[:-1]
    for name in ("include", "src"):
        for i in range(len(parts) - 1, -1, -1):
            if parts[i] == name:
                return "/".join(parts[:i + 1])
    return fallback


def keep(line, added):
    """Whether a `path:N: ...` finding falls on a line the change added.
    Findings for a whole file (line 0) count only for a new file."""
    if added is None:
        return True
    m = re.match(r"(.+?):(\d+):", line)
    if not m:
        return True
    path = m.group(1).replace(os.sep, "/")
    if path not in added:
        return False
    lines = added[path]
    return lines is None or int(m.group(2)) in lines


def run_cpplint(files, root, filters, jobs, added):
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
                if re.search(r":\d+:\s", line):
                    if not keep(line, added):
                        continue
                    errors += 1
                print(line)
    return errors


def main(argv):
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", default=".")
    parser.add_argument("--include-root", default="src")
    parser.add_argument("--filter", action="append", default=[])
    parser.add_argument("--added-lines", metavar="JSON")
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
    added = None
    if args.added_lines:
        with open(args.added_lines, encoding="utf-8") as f:
            added = {path: None if lines is None else set(lines)
                     for path, lines in json.load(f).items()}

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

    fallback = os.path.relpath(os.path.join(repo, args.include_root), repo)
    fallback = "" if fallback == "." else fallback.replace(os.sep, "/")
    groups = {}
    for f in files:
        groups.setdefault(file_root(repo, f, fallback), []).append(f)
    for include_root, group in sorted(groups.items()):
        root = cpplint_root(repo, os.path.join(repo, include_root))
        if run_cpplint(group, root, LAB_FILTERS + args.filter, args.jobs,
                       added):
            failed = True

    includes = [sys.executable, os.path.join(HERE, "check_std_includes.py")]
    if args.added_lines:
        includes.append("--added-lines=" + os.path.abspath(args.added_lines))
    result = subprocess.run(includes + files, capture_output=True, text=True)
    findings = [line for line in result.stdout.splitlines()
                if not line.startswith("Total errors found")
                and line.strip()]
    if findings:
        print("\n".join(findings))
        failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
