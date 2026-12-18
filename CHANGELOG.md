# Changelog

Each release is tagged by date. Each entry says what changed and what a
project that has the conventions must do about it.

## 2026.12.20

- Section 4, rule 1: the build-everything tier moves from each commit to
  each handoff (opening or updating a pull request, merging into
  someone else's branch, passing the work to the next machine). A
  commit on your own branch needs only the quick tier: what the change
  touches, built, tested and linted. New paragraph: run the tier the
  step calls for, not a higher one.
- Section 4, rule 12: a platform's full-suite result carries forward to
  a later commit when the change since then touches no build file,
  dependency pin, shader, reference image, test data, platform-specific
  code or public header, and passes lint and the quick tier where it
  was made. The project's check tool decides; the pull request names
  the commits carried forward.
- Section 6, rule 9: a base library's change must build on all three
  platforms before it merges, not at every step of its development.
- Section 11, rule 6: an agent's report names the commits carried
  forward to each platform's result.

**To do:** `python3 tools/lab/sync.py update`. Have the project's check
tool's quick tier serve for commits and name its heavier tier for the
handoff; for a library section 4 rule 12 names, give the check tool a
way to say whether a result carries forward from a tested commit
(OpenUp: `tools/check.py --carried-from <commit>`).

## 2026.12.19

- Section 4, rule 1: three tiers instead of two. Before a commit, every
  test runs except those labeled `long` (over 5 seconds, labeled by the
  project from measured times, or by hand where it cannot measure),
  plus the long tests of what the change
  touches; everything is still built in every configuration. The full
  suite, long tests included, runs before a merge into the default
  branch on each platform rule 12 names, and should run each night
  where a machine can do it.

**To do:** `python3 tools/lab/sync.py update`. A project whose suite has
tests over 5 seconds labels them `long` (CTest: the `LABELS` property)
from measured times and has its check tool leave them out of the
before-commit run, except for what a change touches. A project without
such tests changes nothing.

## 2026.12.18

- Section 4, rules 6 and 7: where a data test's reference image is made.
  For a public dataset fetched from its own source it is made like any
  other, on Linux with the software renderer, since any machine can fetch
  the data. Only for data that some machines have and others cannot is it
  made on the machine the test runs on. A cloud session that has fetched
  the data may run these tests.

**To do:** `python3 tools/lab/sync.py update`. If a test on fetched public
data has a reference image made on a desk machine, make it again on Linux.

## 2026.12.17

- Section 4, rule 7: a data test may also cover a library's showcase on
  a public dataset too large to ship, and such a dataset may be fetched
  from its own source instead of a data repository. The test is then
  pinned by the SHA-256 of each file it reads rather than a `.dvc` hash.
  The source must be public, versioned and need no account; a tool in
  the repository downloads it, checks it against a recorded checksum and
  derives the test's files reproducibly. Data the lab made, or whose
  source may change or disappear, still goes in a data repository. A
  skipped test names whichever command fetches its data.

**To do:** `python3 tools/lab/sync.py update`. Nothing else: data tests
pinned to a `.dvc` hash are unchanged.

## 2026.12.10

- Section 2, rule 1: an agent may now also merge into its own branch
  and open a pull request without asking. It still asks before
  committing to a branch someone else is working on, anything that
  writes to the default branch, tagging, rewriting history others have
  fetched, deleting a branch it did not make, and pushing to another
  repository.
- Section 2, rule 3 and section 4, rule 1: verification fits what a
  change can affect. A change no build reads (a README, a guide, a plan)
  runs only the checks that read it, and a merge that only settles a
  conflict in such files needs no rebuild.
- Section 4, rule 12 (new): a cross-platform library (OpenUp,
  SurgicalTwin, MinVR), and the software the lab provides for courses
  (CSci 5607 and 5609), is built and fully tested on Linux, Windows and
  macOS before a change merges into the default branch. Web-based
  platforms (the CSci 4611 TypeScript framework) are exempt. Rule 4.5 no
  longer counts "another platform" as lab hardware that may wait; rule
  6.9 points to 4.12.
- Section 11, rule 6 (new): a pull request an agent opens or tests lists,
  for each platform, the machine, the commit and the test counts, and
  the platforms still to test. People need only say it was tested.

**To do:** `python3 tools/lab/sync.py update`. In OpenUp, SurgicalTwin,
MinVR and the CSci 5607 and 5609 course software, test on Windows and macOS before merging into the default
branch, by hand on lab or personal machines until lab CI runners exist.
An agent's instructions that ask it to wait before opening a pull
request or merging the default branch into its own branch can be
dropped.

## 2026.12.9

- Section 10, rule 2: a project's documentation tree may be named `doc/`
  or `docs/`, never both. The entry files pick up
  `docs/conventions.md` as well as `doc/conventions.md`.
- Section 1, rule 2: where data lives on a machine. On lab computers the
  data root is `/vis/data` or `C:\vis\data`. A project may keep its own
  data repository built like `ivlab/vis-data` (SteerSight's
  `steersight-data`), cloned inside the data root. Rules 1.3 and 4.7 now
  say "a data repository" rather than only `ivlab/vis-data`.
- Section 2, rule 1: an agent may commit and push to its own working
  branch without asking, when the work passes the checks, and says so;
  merging, tagging, pull requests, rewriting pushed history and the
  default or shared branches still wait for the person to ask.
- Section 7, rule 5: headers are included by path from their include
  root, and a repository may have one root per library. The C++ kit's
  cpplint now picks each file's root (the nearest `include/`, else
  `src/`, else `cpp.root`), so header guards are checked correctly in
  such repositories.
- On `--staged` and `--changed`, cpplint and the standard-includes check
  now report only added lines, as the spelling check does, so editing an
  old file (a new copyright line) does not bring back its old findings.

**To do:** `python3 tools/lab/sync.py update`. Nothing to rename: a
project with `docs/` keeps it. A project that added
`-build/header_guard` to `cpp.extra_filters` because of several include
roots can remove it. An agent's environment that tells it to commit and
push to its working branch no longer conflicts with rule 2.1.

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
