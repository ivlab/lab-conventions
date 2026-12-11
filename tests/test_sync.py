#!/usr/bin/env python3
# SPDX-License-Identifier: CC0-1.0
# Written in 2026 by the Interactive Visualization Lab at the University of
# Minnesota. To the extent possible under law, the authors have waived all
# copyright and related rights to this file (CC0 1.0; see LICENSE).
#
# Original Author(s) of this File:
#    Dan Keefe, 2026, University of Minnesota
#
# Tests for sync.py and lab_check.py, each in a fresh temporary git
# repository:
#
#   python3 -m unittest discover -s tests
#
# The C++ lint test runs only when clang-format 18 is found (on PATH as
# clang-format-18 or clang-format, or named by LAB_CLANG_FORMAT).

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

SOURCE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SYNC = os.path.join(SOURCE, "sync.py")

GOOD_HEADER = """# Copyright 2026 Interactive Visualization Lab at the University of
# Minnesota. All rights reserved.
#
# Original Author(s) of this File:
#    Test Person, 2026, University of Minnesota
"""


def clean_env():
    """The environment without git variables a caller (or a hook) set."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env["GIT_CONFIG_NOSYSTEM"] = "1"
    return env


def run(args, cwd, check=False):
    out = subprocess.run(args, cwd=cwd, capture_output=True, text=True,
                         env=clean_env())
    if check and out.returncode != 0:
        raise AssertionError("%s failed:\n%s%s" % (args, out.stdout,
                                                    out.stderr))
    return out


def clang_format_18():
    for name in (os.environ.get("LAB_CLANG_FORMAT"), "clang-format-18",
                 "clang-format"):
        path = name and shutil.which(name)
        if path:
            out = subprocess.run([path, "--version"], capture_output=True,
                                 text=True)
            if " 18." in out.stdout:
                return path
    return None


class Repo:
    def __init__(self, tmp, name="demo"):
        self.root = os.path.join(tmp, name)
        os.makedirs(self.root)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Test Person")
        self.git("config", "user.email", "test@umn.edu")

    def git(self, *args, check=True):
        return run(["git"] + list(args), self.root, check)

    def write(self, rel, text):
        path = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def read(self, rel):
        with open(os.path.join(self.root, rel), encoding="utf-8") as f:
            return f.read()

    def exists(self, rel):
        return os.path.exists(os.path.join(self.root, rel))

    def sync(self, *args):
        return run([sys.executable, SYNC] + list(args), self.root)

    def install(self, *args):
        out = self.sync("install", self.root, *args)
        if out.returncode != 0:
            raise AssertionError("install failed:\n" + out.stdout + out.stderr)
        return out

    def lab_check(self, *args):
        return run([sys.executable, os.path.join(self.root, "tools", "lab",
                                                 "lab_check.py")] + list(args),
                   self.root)

    def commit_all(self, message="Start"):
        self.git("add", "--all")
        return self.git("commit", "-q", "-m", message, check=False)


class SyncTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="lab-conventions-test-")
        self.repo = Repo(self.tmp)
        self.repo.write("README.md", "# Demo\n\nA demo repository.\n")

    def tearDown(self):
        shutil.rmtree(self.tmp)

    # -- install --------------------------------------------------------

    def test_install_writes_the_lab_files(self):
        self.repo.install()
        for rel in ("CONVENTIONS.md", "WRITING.md", "PICTURES.md",
                    "CLAUDE.md", "AGENTS.md",
                    ".lab-conventions.json", "tools/lab/sync.py",
                    "tools/lab/lab_check.py",
                    "tools/lab/hooks/pre-commit"):
            self.assertTrue(self.repo.exists(rel), rel)
        self.assertFalse(self.repo.exists(".clang-format"))
        conf = json.loads(self.repo.read(".lab-conventions.json"))
        for rel in ("CONVENTIONS.md", "WRITING.md", "PICTURES.md"):
            self.assertTrue(self.repo.read(rel).startswith(
                "<!-- ivlab/lab-conventions "), rel)
            self.assertNotIn("DRAFT (not yet tagged)", self.repo.read(rel))
            self.assertIn(rel, conf["conventions"]["files"])
        self.assertEqual(conf["project"]["name"], "demo")
        hooks = self.repo.git("config", "core.hooksPath").stdout.strip()
        self.assertEqual(hooks, "tools/lab/hooks")

    def test_claude_and_agents_differ_only_by_the_import(self):
        self.repo.install()
        claude = self.repo.read("CLAUDE.md")
        agents = self.repo.read("AGENTS.md")
        self.assertEqual(claude, agents + "\n@CONVENTIONS.md\n")
        self.assertIn("1. [CONVENTIONS.md](CONVENTIONS.md)", agents)
        self.assertIn("2. [WRITING.md](WRITING.md)", agents)
        self.assertIn("3. [PICTURES.md](PICTURES.md)", agents)

    def test_dry_run_writes_nothing(self):
        out = self.repo.sync("install", self.repo.root, "--dry-run")
        self.assertEqual(out.returncode, 0, out.stdout)
        self.assertIn("dry run", out.stdout)
        self.assertEqual(sorted(os.listdir(self.repo.root)),
                         [".git", "README.md"])

    def test_second_install_is_up_to_date(self):
        self.repo.install()
        out = self.repo.install()
        self.assertIn("(up to date)", out.stdout)

    def test_unmanaged_claude_md_blocks_install(self):
        self.repo.write("CLAUDE.md", "# My own rules\n")
        out = self.repo.sync("install", self.repo.root)
        self.assertEqual(out.returncode, 1)
        self.assertIn("CLAUDE.md exists and was not written by sync.py",
                      out.stdout)
        self.assertEqual(self.repo.read("CLAUDE.md"), "# My own rules\n")
        self.assertFalse(self.repo.exists("CONVENTIONS.md"))
        self.repo.install("--overwrite")
        self.assertIn("Generated by tools/lab/sync.py",
                      self.repo.read("CLAUDE.md"))

    def test_existing_hook_is_left_alone(self):
        hook = os.path.join(self.repo.root, ".git", "hooks", "pre-commit")
        with open(hook, "w") as f:
            f.write("#!/bin/sh\nexit 0\n")
        out = self.repo.install()
        self.assertIn("hooks of its own", out.stdout)
        self.assertEqual(self.repo.git("config", "core.hooksPath",
                                       check=False).stdout.strip(), "")

    def test_update_from_a_source_directory(self):
        self.repo.install()
        self.repo.write("CONVENTIONS.md", "edited\n")
        out = run([sys.executable,
                   os.path.join(self.repo.root, "tools", "lab", "sync.py"),
                   "update", "--source", SOURCE], self.repo.root)
        self.assertEqual(out.returncode, 1)
        self.assertIn("edited here since sync.py wrote it", out.stdout)

    # -- lab_check ------------------------------------------------------

    def test_clean_repository_passes(self):
        self.repo.install()
        self.assertEqual(self.repo.commit_all().returncode, 0)
        out = self.repo.lab_check("--all")
        self.assertEqual(out.returncode, 0, out.stdout)
        self.assertIn("lab_check: passed", out.stdout)

    def test_file_without_header_is_refused_at_commit(self):
        self.repo.install()
        self.repo.commit_all()
        code = "".join("print(%d)\n" % i for i in range(20))
        self.repo.write("tool.py", code)
        out = self.repo.commit_all("Add tool")
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("headers", out.stdout + out.stderr)
        self.repo.write("tool.py", GOOD_HEADER + code)
        self.assertEqual(self.repo.commit_all("Add tool").returncode, 0)

    def test_hook_works_in_a_worktree(self):
        self.repo.install()
        self.assertEqual(self.repo.commit_all().returncode, 0)
        tree = os.path.join(self.tmp, "tree")
        self.repo.git("worktree", "add", "-q", "-b", "side", tree)
        with open(os.path.join(tree, "notes.md"), "w") as f:
            f.write("Notes.\n")
        run(["git", "add", "notes.md"], tree, check=True)
        out = run(["git", "commit", "-q", "-m", "Notes"], tree)
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        with open(os.path.join(tree, "notes.md"), "a") as f:
            f.write("The colour.\n")
        run(["git", "add", "notes.md"], tree, check=True)
        out = run(["git", "commit", "-q", "-m", "Colour"], tree)
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("notes.md:2:", out.stdout + out.stderr)

    def test_small_files_need_no_header(self):
        self.repo.install()
        self.repo.commit_all()
        body = "".join("x%d = %d\n" % (i, i) for i in range(14))
        self.repo.write("small.py", "# A comment.\n\n" + body)
        self.repo.git("add", "small.py")
        self.assertEqual(self.repo.lab_check("--staged").returncode, 0)
        self.repo.write("small.py", body + "x14 = 14\n")
        self.repo.git("add", "small.py")
        out = self.repo.lab_check("--staged")
        self.assertEqual(out.returncode, 1, out.stdout)
        self.assertIn("small.py:1: file header lacks", out.stdout)

    def test_british_spelling_fails(self):
        self.repo.install()
        self.repo.write("tool.py", GOOD_HEADER + "colour = 1\n"
                        "# A MonoBehaviour is Unity's name, not ours.\n")
        self.repo.git("add", "tool.py")
        out = self.repo.lab_check("--staged")
        self.assertEqual(out.returncode, 1)
        self.assertIn("colour", out.stdout)
        self.assertIn("color", out.stdout)
        self.assertNotIn("monobehaviour", out.stdout.lower())

    def test_old_text_is_not_held_to_the_rules(self):
        # A file from before the conventions: no header, a British word.
        self.repo.write("old.py", "colour = 1\nx = 2\n")
        self.repo.commit_all("Old")
        self.repo.install()
        self.repo.commit_all()
        self.repo.write("old.py", "colour = 1\nx = 3\n")
        self.repo.git("add", "old.py")
        out = self.repo.lab_check("--staged")
        self.assertEqual(out.returncode, 0, out.stdout)
        self.repo.write("old.py", "colour = 1\nx = 3\ngrey = 4\n")
        self.repo.git("add", "old.py")
        out = self.repo.lab_check("--staged")
        self.assertEqual(out.returncode, 1, out.stdout)
        self.assertIn("old.py:3:", out.stdout)
        self.assertNotIn("old.py:1:", out.stdout)
        self.repo.commit_all("More")  # refused by the hook
        self.repo.git("checkout", "-q", "-b", "work")
        self.repo.write("old.py", "colour = 1\nx = 3\ngray = 4\n")
        self.repo.git("add", "old.py")
        self.repo.git("commit", "-q", "-m", "Gray")
        self.assertEqual(self.repo.lab_check("--changed", "main").returncode,
                         0)
        out = self.repo.lab_check("--all")
        self.assertEqual(out.returncode, 1)
        self.assertIn("old.py:1:", out.stdout)

    def test_local_edit_is_drift_warning(self):
        self.repo.install()
        self.repo.write("CONVENTIONS.md",
                        self.repo.read("CONVENTIONS.md") + "\nlocal\n")
        out = self.repo.lab_check("--all")
        self.assertEqual(out.returncode, 0, out.stdout)
        self.assertIn("CONVENTIONS.md: edited here", out.stdout)
        self.assertEqual(self.repo.lab_check("--all", "--strict").returncode,
                         1)

    def test_hand_edited_claude_md_fails(self):
        self.repo.install()
        self.repo.write("CLAUDE.md", self.repo.read("CLAUDE.md") + "more\n")
        out = self.repo.lab_check("--all")
        self.assertEqual(out.returncode, 1)
        self.assertIn("CLAUDE.md: differs", out.stdout)
        run([sys.executable,
             os.path.join(self.repo.root, "tools", "lab", "sync.py"),
             "entry"], self.repo.root, check=True)
        self.assertEqual(self.repo.lab_check("--all").returncode, 0)

    # -- C++ kit --------------------------------------------------------

    def test_cpp_kit(self):
        tool = clang_format_18()
        if not tool:
            self.skipTest("clang-format 18 not found")
        os.environ["LAB_CLANG_FORMAT"] = tool
        self.repo.write("src/demo/thing.h", "")
        self.repo.install("--with", "cpp")
        self.assertTrue(self.repo.exists(".clang-format"))
        header = GOOD_HEADER.replace("# ", "// ").replace("#\n", "//\n")
        self.repo.write("src/demo/thing.h", header + """
#ifndef DEMO_THING_H_
#define DEMO_THING_H_

#include <string>

namespace demo {

inline std::string Name() { return "thing"; }

}  // namespace demo

#endif  // DEMO_THING_H_
""")
        self.repo.git("add", "--all")
        out = self.repo.lab_check("--staged")
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.repo.write("src/demo/thing.h",
                        self.repo.read("src/demo/thing.h").replace(
                            "#include <string>\n", ""))
        self.repo.git("add", "--all")
        out = self.repo.lab_check("--staged")
        self.assertEqual(out.returncode, 1, out.stdout)

    def test_cpp_kit_holds_only_what_a_change_adds(self):
        tool = clang_format_18()
        if not tool:
            self.skipTest("clang-format 18 not found")
        os.environ["LAB_CLANG_FORMAT"] = tool
        header = GOOD_HEADER.replace("# ", "// ").replace("#\n", "//\n")
        # An old file, committed before the conventions came, with an old
        # finding: std::sqrt without <cmath>. Its include root is
        # libs/demo/include, so its guard is DEMO_THING_H_.
        body = """
#ifndef DEMO_THING_H_
#define DEMO_THING_H_

#include <string>

namespace demo {

inline double Root(double x) { return std::sqrt(x); }
inline std::string Name() { return "thing"; }

}  // namespace demo

#endif  // DEMO_THING_H_
"""
        self.repo.write("libs/demo/include/demo/thing.h", header + body)
        self.repo.commit_all("Old file")
        self.repo.install("--with", "cpp")
        out = self.repo.lab_check("--all")
        self.assertEqual(out.returncode, 1, out.stdout)
        self.assertIn("std::sqrt", out.stdout)
        self.assertNotIn("header_guard", out.stdout)
        # Editing its header block does not bring the old finding back.
        self.repo.write("libs/demo/include/demo/thing.h",
                        header.replace("Test Person", "Other Person")
                        + body)
        self.repo.git("add", "--all")
        out = self.repo.lab_check("--staged")
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        # A new line with the same mistake is reported.
        self.repo.write("libs/demo/include/demo/thing.h",
                        header + body.replace(
                            "inline std::string", "inline double Sin(double"
                            " x) { return std::sin(x); }\ninline std::"
                            "string"))
        self.repo.git("add", "--all")
        out = self.repo.lab_check("--staged")
        self.assertEqual(out.returncode, 1, out.stdout)
        self.assertIn("thing.h:", out.stdout)
        # Removing an include another line needs is reported, although
        # the line that needs it is unchanged.
        self.repo.write("libs/demo/include/demo/thing.h",
                        header + body.replace("#include <string>\n", ""))
        self.repo.git("add", "--all")
        out = self.repo.lab_check("--staged")
        self.assertEqual(out.returncode, 1, out.stdout)


if __name__ == "__main__":
    unittest.main()
