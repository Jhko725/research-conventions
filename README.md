# research-conventions

The package `conventions` holds the checks of code and documents that several research
repositories share, and runs them as the command `conv`. Each repository that adopts
it states its own facts, such as its package name and the paths where the strict rules
apply, in a `[tool.conventions]` table of its `pyproject.toml`; the checks hold no fact
about any one repository.

```console
$ uv run conv check <name> [arguments]
```

`conv` finds the repository root as the nearest directory, from the working directory
upward, whose `pyproject.toml` has the table, and exits with code 2 when there is none.

## Adopting the package

An adopter pins the package by a git tag in its `dev` dependency group, and adds the
table with at least the key `package`:

```toml
[dependency-groups]
dev = [
    "conventions @ git+https://github.com/Jhko725/research-conventions@<tag>",
]

[tool.conventions]
package = "my_package"
```

The keys of the table and their defaults are listed in `docs/coding-standards.md`.

## Working on this repository

The commands are recipes of the `justfile`. `uv run just --list` prints them:

```console
$ uv sync
$ uv run just --list
```

`uv run just check` runs the hooks of `prek.toml` and the type check, and
`uv run just test` runs the tests.

## License

The package is licensed under the GNU General Public License, version 3 or later; see
`LICENSE`.
