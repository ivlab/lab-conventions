# Changelog

Each release is tagged by date. Each entry says what changed and what a
project that has the conventions must do about it.

## 2026.12.8

- Two guides join the conventions and are copied into every repository
  beside `CONVENTIONS.md`: `WRITING.md`, how to write guides, tutorials
  and READMEs for the people who use the software, and `PICTURES.md`,
  how to compose and check a picture people will see (a golden a page
  shows, a README or website image), drawn from art and design,
  perception research and visualization's guidance on figures and 3D.
  Both are drafts for Dan to correct. `CLAUDE.md` and `AGENTS.md` list
  them.
- Section 4, rule 11 (new): a picture committed for people to see passes
  `PICTURES.md`'s check, looked at at the size it is shown; a person
  chooses each showcase image.
- Section 6, rule 19 (new): pages for users follow `WRITING.md`.

**To do:** `python3 tools/lab/sync.py update`. A project with its own
writing guide moves what is general into `WRITING.md` (by a pull request
here) and keeps only its own rules in `doc/conventions.md`. Pictures
already committed are brought to `PICTURES.md` as they are next
touched; no sweep is required.

## 2026.12.7

- Section 6, rules 14-18 (new): comments and documentation. A usage
  example in every public class's doc comment; self-documenting names;
  comments that say what the code cannot, never restating it; doc-tool
  form with the lightest markup and nothing hand-aligned; a doc tool
  warns on undocumented classes, not every member.

**To do:** `python3 tools/lab/sync.py update`. The rules apply to code
as it is written or touched; no sweep is required.

## 2026.12.6

- Section 4, rule 7 (new): an application built on a lab dataset has a
  render test on its real data, pinned to the data's version, labeled
  `data`, skipped without the data, and run on lab machines and desks
  rather than GitHub's runners. Rules 6 and 9 say so; old rules 7-9 are
  now 8-10.

**To do:** `python3 tools/lab/sync.py update`. An application on lab
data adds its data test (OpenUp's library is unaffected).

## 2026.12.5

- Section 3: a file with fewer than 15 lines of code (blank lines and
  comments not counted) may go without the header; the header check
  counts them.

**To do:** `python3 tools/lab/sync.py update`.

## 2026.12.4

- The spelling check accepts Unity's `MonoBehaviour` (a `NAMES` list in
  `check_spelling.py` for names other people chose).

**To do:** `python3 tools/lab/sync.py update`.

## 2026.12.3

- Fix: in a git worktree the pre-commit hook found no CLAUDE.md or
  AGENTS.md and failed every commit. `lab_check.py` and `sync.py` now find
  the repository from their own place in it, not from git.

**To do:** `python3 tools/lab/sync.py update`.

## 2026.12.2

- On a commit (`--staged`) or a branch (`--changed`), the header check
  reads only new files and the spelling check only added lines. Old text
  is reported by `lab_check.py --all` and fixed when someone chooses to.

**To do:** `python3 tools/lab/sync.py update`.

## 2026.12.1

- The repository is licensed CC0 1.0 (public domain): a LICENSE file,
  and CC0 headers on the tools.

**To do:** `python3 tools/lab/sync.py update`. Nothing else changes.

## 2026.12 (approved 2026-12-07)

The first release.

- `CONVENTIONS.md`, Parts A to C: data and privacy, git, licensing and
  attribution, testing, versions, code in every language, C++, CMake,
  C#/Unity, repository layout, agent rules; tips for working with agents.
- `sync.py` with `install`, `update` and `entry`.
- `lab_check.py`, running the header, spelling, entry-file and
  drift checks, and, with the C++ kit, clang-format, cpplint and the
  standard-includes check. A pre-commit hook.

**To do:** run `python3 sync.py install <repo>` (with `--with cpp` for a
C++ repository) and commit what it writes.
