# Changelog

Each release is tagged by date. Each entry says what changed and what a
project that has the conventions must do about it.

## 2026.12 (draft, not yet released)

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
