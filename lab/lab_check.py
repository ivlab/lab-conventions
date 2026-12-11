#!/usr/bin/env python3
# SPDX-License-Identifier: CC0-1.0
# Written in 2026 by the Interactive Visualization Lab at the University of
# Minnesota. To the extent possible under law, the authors have waived all
# copyright and related rights to this file (CC0 1.0; see LICENSE).
#
# Original Author(s) of this File:
#    Dan Keefe, 2026, University of Minnesota
#
# lab_check.py -- every lab check, in one command, for the pre-commit hook
# and CI (CONVENTIONS.md, Part C):
#
#   headers    every source file has the header block (section 3)
#   spelling   American English (section 6)
#   entry      CLAUDE.md and AGENTS.md are as sync.py writes them (section 10)
#   drift      the lab's files are unedited copies; with --online, also
#              that they are the latest release. Warns, never fails.
#   cpp        with the cpp kit: clang-format, cpplint, includes (section 7)
#
#   python3 tools/lab/lab_check.py --staged          (the pre-commit hook)
#   python3 tools/lab/lab_check.py --changed origin/main   (CI on a branch)
#   python3 tools/lab/lab_check.py --all             (audit a repository)
#   python3 tools/lab/lab_check.py FILE...
#
# With --staged or --changed, the rules hold for what the change adds, so
# a repository can adopt them without first fixing every old file: the
# header check reads only new files, and the spelling check, cpplint and
# the includes check only added lines (clang-format still reads whole
# changed files). --all and FILE... report everything. Exit status 1 when
# any check other than drift finds a problem (with --strict, drift too).

import argparse
import os
import json
import subprocess
import sys
import tempfile
import urllib.request

HERE = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, HERE)

import check_headers  # noqa: E402
import check_spelling  # noqa: E402
import labconf  # noqa: E402

VERSION_URL = ("https://raw.githubusercontent.com/ivlab/lab-conventions/"
               "main/VERSION")


def repo_root():
    # Installed, this file is <repo>/tools/lab/lab_check.py. Asking git
    # instead goes wrong in a hook: git sets GIT_DIR, and in a worktree
    # that makes rev-parse name tools/lab as the top.
    return os.path.dirname(os.path.dirname(HERE))


def report(name, problems):
    for p in problems:
        print(p)
    status = "ok" if not problems else "%d problem(s)" % len(problems)
    print("lab_check: %-8s %s" % (name, status))
    return len(problems)


def check_entry(root, conf):
    version = conf["conventions"].get("version", "?")
    problems = []
    for name, for_claude in (("CLAUDE.md", True), ("AGENTS.md", False)):
        path = os.path.join(root, name)
        want = labconf.entry_text(root, conf, version, for_claude)
        have = None
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                have = f.read()
        if have != want:
            problems.append(
                "%s: %s; regenerate it with: python3 tools/lab/sync.py "
                "entry (CONVENTIONS.md, section 10)"
                % (name, "missing" if have is None else
                   "differs from what sync.py writes"))
    return problems


def check_drift(root, conf, online):
    problems = []
    files = conf["conventions"].get("files", {})
    if not files:
        return ["%s: no lab files recorded; run sync.py install"
                % labconf.CONFIG_NAME]
    for rel, digest in sorted(files.items()):
        path = os.path.join(root, rel)
        if not os.path.exists(path):
            problems.append("%s: missing (a lab file; run sync.py update)"
                            % rel)
        elif labconf.sha256_file(path) != digest:
            problems.append("%s: edited here; change it in "
                            "ivlab/lab-conventions instead, then sync" % rel)
    if online:
        try:
            with urllib.request.urlopen(VERSION_URL, timeout=10) as r:
                latest = r.read().decode().strip()
            have = conf["conventions"].get("version")
            if latest != have:
                problems.append("CONVENTIONS.md: %s here, %s released; run "
                                "python3 tools/lab/sync.py update"
                                % (have, latest))
        except OSError as e:
            problems.append("could not read the latest version (%s)" % e)
    return problems


def main(argv):
    parser = argparse.ArgumentParser(
        description="Run the lab's checks (CONVENTIONS.md, Part C).")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--staged", action="store_true")
    mode.add_argument("--changed", metavar="BASE")
    mode.add_argument("--all", action="store_true")
    parser.add_argument("--online", action="store_true",
                        help="also check for a newer release")
    parser.add_argument("--strict", action="store_true",
                        help="let drift fail the run too")
    parser.add_argument("--repo", help="the repository (default: this one)")
    parser.add_argument("files", nargs="*")
    args = parser.parse_args(argv)

    root = os.path.abspath(args.repo) if args.repo else repo_root()
    conf = labconf.load_config(root)
    if args.files:
        selected = labconf.select_files(root, "paths", paths=args.files)
    elif args.changed:
        selected = labconf.select_files(root, "changed", base=args.changed)
    elif args.all:
        selected = labconf.select_files(root, "all")
    else:
        selected = labconf.select_files(root, "staged")
    if args.all or args.files:
        added = {f: None for f in selected}
    else:
        added = labconf.added_lines(
            root, "changed" if args.changed else "staged", args.changed)
    managed = set(labconf.managed_files(conf)) | {"CLAUDE.md", "AGENTS.md"}
    selected = [f for f in selected
                if not labconf.is_excluded(f, conf) and f not in managed]
    project = conf["project"]

    def ext(f):
        return os.path.splitext(f)[1].lower()

    header_exts = project.get("header_extensions",
                              labconf.DEFAULT_HEADER_EXTENSIONS)
    failures = 0

    problems = []
    for f in selected:
        if ext(f) in header_exts and added.get(f, ()) is None:
            for line, msg in check_headers.check_file(os.path.join(root, f)):
                problems.append("%s:%d: %s" % (f, line, msg))
    failures += report("headers", problems)

    problems = []
    allow = project.get("spelling_allow", [])
    for f in selected:
        if ext(f) in header_exts or ext(f) in labconf.TEXT_EXTENSIONS:
            lines = added.get(f, ())
            for line, col, msg in check_spelling.check_file(
                    os.path.join(root, f), allow):
                if lines is not None and line not in lines:
                    continue
                problems.append("%s:%d:%d: %s" % (f, line, col, msg))
    failures += report("spelling", problems)

    failures += report("entry", check_entry(root, conf))

    drift = report("drift", check_drift(root, conf, args.online))
    if args.strict:
        failures += drift

    if "cpp" in conf["conventions"].get("kits", []):
        cpp = project.get("cpp", {})
        dirs = cpp.get("dirs", ["."])
        files = [f for f in selected if ext(f) in labconf.CPP_EXTENSIONS
                 and (dirs == ["."] or any(f.startswith(d.rstrip("/") + "/")
                                           for d in dirs))]
        cmd = [sys.executable, os.path.join(HERE, "cpp", "lint_cpp.py"),
               "--repo", root, "--include-root", cpp.get("root", ".")]
        for flt in cpp.get("extra_filters", []):
            cmd.append("--filter=" + flt)
        status = 0
        if files:
            with tempfile.TemporaryDirectory() as tmp:
                if not (args.all or args.files):
                    whole = labconf.removed_includes(
                        root, "changed" if args.changed else "staged",
                        args.changed)
                    path = os.path.join(tmp, "added.json")
                    with open(path, "w", encoding="utf-8") as out:
                        json.dump({f: None if f in whole
                                   or added.get(f, ()) is None
                                   else sorted(added.get(f, ()))
                                   for f in files}, out)
                    cmd.append("--added-lines=" + path)
                status = subprocess.run(cmd + files).returncode
        print("lab_check: %-8s %s" % ("cpp", "ok" if status == 0 else
                                       "problems above"))
        failures += 1 if status else 0

    if failures:
        print("lab_check: FAILED (CONVENTIONS.md names each rule)")
        return 1
    print("lab_check: passed")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
