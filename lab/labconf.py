# SPDX-License-Identifier: CC0-1.0
# Written in 2026 by the Interactive Visualization Lab at the University of
# Minnesota. To the extent possible under law, the authors have waived all
# copyright and related rights to this file (CC0 1.0; see LICENSE).
#
# Original Author(s) of this File:
#    Dan Keefe, 2026, University of Minnesota
#
# labconf.py -- what the lab's tools share: a repository's
# .lab-conventions.json, which files a check looks at, and the agent entry
# files (CLAUDE.md, AGENTS.md) that sync.py writes and lab_check.py
# verifies.
#
# .lab-conventions.json has two parts. "conventions" is written by sync.py
# and never edited by hand: the version installed, its source, the kits
# (such as "cpp") and a sha256 for every file sync.py manages. "project"
# is the repository's own and sync.py only fills in what is missing:
#
#   name                the project's name, for the entry files
#   exclude             globs (relative to the repository root) no check
#                       reads, on top of the lab defaults below
#   header_extensions   source files the header check reads
#   spelling_allow      words the spelling check accepts here
#   context_files       extra files the entry files point agents at:
#                       [{"path": ..., "what": ...}]
#   cpp                 {"root": include root for header guards in a
#                        file with no include/ or src/ folder above it,
#                        "dirs": directories C++ lint covers,
#                        "extra_filters": cpplint filters beyond the lab's}

import fnmatch
import hashlib
import json
import os
import subprocess

CONFIG_NAME = ".lab-conventions.json"
SOURCE_URL = "https://github.com/ivlab/lab-conventions"

# Never read by any check: other people's code, build output, editor and
# engine folders.
DEFAULT_EXCLUDE = [
    ".git/**", "third_party/**", "**/third_party/**", "build/**",
    "build-*/**", "**/_deps/**", "node_modules/**", "**/node_modules/**",
    "Library/**", "Temp/**", "Logs/**", "obj/**", ".venv/**", "**/.venv/**",
    "**/*.min.js", "tools/lab/cpp/cpplint.py",
]

DEFAULT_HEADER_EXTENSIONS = [".h", ".hpp", ".c", ".cc", ".cpp", ".cs", ".py",
                             ".sh", ".ts"]
TEXT_EXTENSIONS = [".md", ".txt", ".cmake", ".json", ".yml", ".yaml"]
CPP_EXTENSIONS = [".h", ".hpp", ".cc", ".cpp"]

# The files the entry files point at, in reading order, when they exist.
# The lab's documents sync.py copies into every repository, verbatim and
# stamped with their version.
LAB_DOCUMENTS = ("CONVENTIONS.md", "WRITING.md", "PICTURES.md")

CONTEXT_FILES = [
    ("CONVENTIONS.md", "the lab's rules, for every IV/LAB repository. "
     "Copied from ivlab/lab-conventions; never edit it here."),
    ("WRITING.md", "how to write guides, tutorials and READMEs for the "
     "people who use the software. Copied from ivlab/lab-conventions."),
    ("PICTURES.md", "how to compose and check a picture people will see: "
     "a golden on a page, a README or website image. Copied from "
     "ivlab/lab-conventions."),
    ("CONTRIBUTING.md", "how to build, test and submit changes in this "
     "repository."),
    ("doc/conventions.md", "rules only this project has."),
    ("docs/conventions.md", "rules only this project has."),
    ("AI-CONTEXT.md", "this project's decisions, their reasons, its "
     "history and open questions. Long: read the sections your task "
     "touches."),
]


def load_config(root):
    path = os.path.join(root, CONFIG_NAME)
    if not os.path.exists(path):
        return {"conventions": {}, "project": {}}
    with open(path, encoding="utf-8") as f:
        conf = json.load(f)
    conf.setdefault("conventions", {})
    conf.setdefault("project", {})
    return conf


def save_config(root, conf):
    with open(os.path.join(root, CONFIG_NAME), "w", encoding="utf-8") as f:
        json.dump(conf, f, indent=2, sort_keys=True)
        f.write("\n")


def project_defaults(root):
    """The "project" part sync.py starts a repository with."""
    cpp_dirs = [d for d in ("src", "include", "tests", "examples", "apps")
                if os.path.isdir(os.path.join(root, d))]
    return {
        "name": os.path.basename(os.path.abspath(root)),
        "exclude": [],
        "header_extensions": list(DEFAULT_HEADER_EXTENSIONS),
        "spelling_allow": [],
        "context_files": [],
        "cpp": {"root": "src" if os.path.isdir(os.path.join(root, "src"))
                else ".",
                "dirs": cpp_dirs or ["."],
                "extra_filters": []},
    }


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 16), b""):
            h.update(block)
    return h.hexdigest()


def managed_files(conf):
    return sorted(conf.get("conventions", {}).get("files", {}))


def is_excluded(rel, conf):
    rel = rel.replace(os.sep, "/")
    patterns = DEFAULT_EXCLUDE + conf.get("project", {}).get("exclude", [])
    for pattern in patterns:
        if fnmatch.fnmatch(rel, pattern):
            return True
        # "dir/**" also matches the directory's own files at any depth.
        if pattern.endswith("/**") and rel.startswith(pattern[:-3] + "/"):
            return True
    return False


def git(root, *args):
    result = subprocess.run(["git", "-C", root] + list(args),
                            capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError("git %s failed: %s" % (" ".join(args),
                                                 result.stderr.strip()))
    return result.stdout


def select_files(root, mode, base=None, paths=None):
    """Repository-relative paths to check, before exclusion.

    mode "staged": what the next commit adds or changes; "changed": what
    differs from `base` (a commit, branch or tag), committed or not, plus
    untracked files; "all": every file git tracks; "paths": `paths`.
    """
    if mode == "paths":
        return sorted(os.path.relpath(os.path.abspath(p), root)
                      for p in paths)
    if mode == "staged":
        out = git(root, "diff", "--cached", "--name-only",
                  "--diff-filter=ACMR")
    elif mode == "changed":
        out = git(root, "diff", "--name-only", "--diff-filter=ACMR", base)
        out += git(root, "ls-files", "--others", "--exclude-standard")
    else:
        out = git(root, "ls-files")
    files = {line.strip() for line in out.splitlines() if line.strip()}
    return sorted(f for f in files if os.path.isfile(os.path.join(root, f)))


def added_lines(root, mode, base=None):
    """What a change adds, for the checks that hold only new text to the
    rules: {path: set of added line numbers}, or {path: None} for a file
    the change creates. mode "staged" or "changed", as in select_files.
    """
    if mode == "staged":
        diff = ["diff", "--cached"]
    else:
        diff = ["diff", base]
    added = {}
    for path in git(root, *diff, "--name-only",
                    "--diff-filter=A").splitlines():
        added[path.strip()] = None
    if mode == "changed":
        for path in git(root, "ls-files", "--others",
                        "--exclude-standard").splitlines():
            added[path.strip()] = None
    current = None
    for line in git(root, *diff, "-U0", "--no-color", "--no-ext-diff",
                    "--diff-filter=CMR").splitlines():
        if line.startswith("+++ "):
            current = line[6:] if line.startswith("+++ b/") else None
            if current is not None:
                added.setdefault(current, set())
        elif line.startswith("@@") and current is not None:
            # @@ -old[,n] +new[,count] @@
            new = line.split(" ")[2][1:]
            start, _, count = new.partition(",")
            count = int(count) if count else 1
            added[current].update(range(int(start), int(start) + count))
    return added


def removed_includes(root, mode, base=None):
    """The files from which a change removes an #include line, mode as in
    added_lines. Their include findings may sit on lines the change did
    not touch, so the C++ checks read them whole."""
    diff = ["diff", "--cached"] if mode == "staged" else ["diff", base]
    paths, current = set(), None
    for line in git(root, *diff, "-U0", "--no-color", "--no-ext-diff",
                    "--diff-filter=MR").splitlines():
        if line.startswith("--- "):
            current = None
        elif line.startswith("+++ "):
            current = line[6:] if line.startswith("+++ b/") else None
        elif (current and line.startswith("-")
              and line[1:].lstrip().startswith("#include")):
            paths.add(current)
    return paths


def entry_text(root, conf, version, for_claude):
    """The text of CLAUDE.md (for_claude) or AGENTS.md: the same body, and
    for Claude Code an import of CONVENTIONS.md so it is read at start."""
    name = conf.get("project", {}).get("name") or os.path.basename(
        os.path.abspath(root))
    # The lab's documents are listed even before sync.py has written them.
    files = [(path, what) for path, what in CONTEXT_FILES
             if path in LAB_DOCUMENTS
             or os.path.exists(os.path.join(root, path))]
    for extra in conf.get("project", {}).get("context_files", []):
        files.append((extra["path"], extra["what"]))
    lines = [
        "<!-- Generated by tools/lab/sync.py from ivlab/lab-conventions "
        "%s. Do not edit:" % version,
        "     CLAUDE.md and AGENTS.md are kept identical so Claude Code and "
        "Codex start",
        "     from the same instructions (CONVENTIONS.md, section 10). Put "
        "project rules",
        "     in CONTRIBUTING.md or doc(s)/conventions.md, then run: "
        "python3 tools/lab/sync.py entry -->",
        "",
        "# %s: agent entry point" % name,
        "",
        "This file is the same for Claude Code (CLAUDE.md) and Codex "
        "(AGENTS.md).",
        "Read these before working here:",
        "",
    ]
    for i, (path, what) in enumerate(files, 1):
        lines.append("%d. [%s](%s): %s" % (i, path, path, what))
    lines += [
        "",
        "People, Claude Code and Codex all work in this repository. Write "
        "what you",
        "learn (a decision, a lesson, a rule) into these files, in the same "
        "change",
        "that acts on it, never only into one tool's private memory "
        "(CONVENTIONS.md,",
        "section 10). Run `python3 tools/lab/lab_check.py --staged` before "
        "a commit.",
    ]
    if for_claude:
        lines += ["", "@CONVENTIONS.md"]
    return "\n".join(lines) + "\n"
