# ivlab/lab-conventions

The software engineering conventions of the Interactive Visualization Lab
(IV/LAB) at the University of Minnesota, and the small tools that put them
into a repository and check them.

- [CONVENTIONS.md](CONVENTIONS.md): the rules. Part A is required, Part B
  is tips for working with AI agents, Part C says how the file is kept.
- [WRITING.md](WRITING.md) and [PICTURES.md](PICTURES.md): the guides to
  writing for the people who use the software and to making pictures
  people will see, which the rules point to.
- `sync.py`: copies the conventions and the checks into a repository and
  keeps them current.
- `lab/`: the checks (file headers, American spelling, the agent
  entry files, drift) and the git hook that runs them.
- `kits/cpp/`: the C++ kit (clang-format 18.1.8 settings, cpplint, the
  standard-includes check).

## Adopting the conventions in a repository

From a clone of this repository:

```bash
python3 sync.py install ~/path/to/repo --dry-run
```

```bash
python3 sync.py install ~/path/to/repo --with cpp
```

The dry run lists what would be written. `install` writes
`CONVENTIONS.md`, `WRITING.md`, `PICTURES.md`, generated `CLAUDE.md`
and `AGENTS.md`, `tools/lab/`, `.lab-conventions.json` and, with
`--with cpp`, `.clang-format`. It stops
rather than overwrite a file it did not write (an existing `CLAUDE.md`,
say); move that file's project rules into `CONTRIBUTING.md` or
`doc/conventions.md` (or `docs/`), then rerun, or pass `--overwrite`. It turns on the
pre-commit hook unless the repository has hooks of its own, in which
case it prints the line to add to them.

Project settings (a name, extra exclusions, words the spelling check
allows, C++ directories) go in
the `"project"` part of `.lab-conventions.json`; `sync.py` never changes
them.

## Inside a repository that has them

```bash
python3 tools/lab/lab_check.py --staged
```

```bash
python3 tools/lab/lab_check.py --changed origin/main
```

```bash
python3 tools/lab/sync.py update
```

The first is what the pre-commit hook runs; the second is for CI on a
branch; the third installs the latest release.

## Changing the conventions

Open a pull request here; Dan Keefe approves changes. Each release is
tagged by date and listed in [CHANGELOG.md](CHANGELOG.md) with what a
project must do about it. A release's pull request sets `VERSION` and
adds its CHANGELOG entry; when it is merged into `main`, the
`tag-release` workflow tags that version on the merge, so nobody tags by
hand. If the workflow fails, its log says why (no CHANGELOG entry, or
`VERSION` not a date); it can be run again from the Actions page. Run
the tests first:

```bash
python3 -m unittest discover -s tests
```

## License

[CC0 1.0](LICENSE): the conventions and the tools are dedicated to the
public domain, to copy and adapt freely. `kits/cpp/cpplint.py` is
Google's, under its own BSD license (in its header).
