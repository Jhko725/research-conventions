---
type: architecture
status: current
updated: 2026-12-10
sources:
  - "The plan of round 1, plans/2026-12-10-bootstrap.md, unit 5, item 9"
---

# Architecture

The package `conventions` is a set of checks, each a module with one function `main`,
and a command `conv` that finds the repository's configuration and calls the check that
a name selects. Every fact about the repository being checked comes from its
`[tool.conventions]` table, which `config.py` reads into one `Config`; a check holds no
such fact itself ([`coding-standards.md`](coding-standards.md) § Rules).

## Module map

```text
src/conventions/
├── __init__.py        the package docstring
├── cli.py             `conv`: the registries CHECKS and COMMANDS, and the dispatch
├── config.py          Config and its records, read from [tool.conventions] by load
├── markdown.py        the section tree of a Markdown document, for every check that reads Markdown
├── bibliography.py    `conv references`: docs/references.md generated from docs/references.bib
├── test_index.py      `conv test-index`: one line per test, for the test-reviewer agent
└── checks/            one module per `conv check <name>`, and `adr.py` beside `docs.py`
    ├── adr.py         rule 6 of the document rules: an ADR, its successor and the index
    ├── changes.py     each review round of a change document covers the files changed in it
    ├── containers.py  which class holds which kind of value
    ├── dependencies.py  declared packages and the import rules
    ├── docs.py        the document rules, with the built-in document types
    ├── docstrings.py  docstring headers, private docstrings, module length
    ├── handoff.py     a handoff names files, lines, recipes and tests that exist (by hand)
    ├── md_math.py     math that survives GitHub's rendering, and the frontmatter
    ├── references.py  citations and relative links resolve; the page is generated
    ├── spelling.py    the British -ise families that codespell misses
    └── tests.py       the protects marker and the private imports of the tests
```

`markdown.py` is the one place that walks the tokens of `markdown-it-py`: the checks
that read Markdown go to a section by its title and read its tables, links and fenced
blocks from the tree. `references.py` imports `bibliography.py` to render the page it
compares with `docs/references.md`.

## One call of `conv check`

A call such as `conv check docs` runs through three modules.

1. `cli.main` parses the arguments. The word after `check` is looked up in `CHECKS`; a
   name that is not registered prints the registered names and exits with code 2. A
   command, such as `conv references`, is looked up in `COMMANDS` instead.
2. `config.load` finds the repository root: the nearest directory, from the working
   directory upward, whose `pyproject.toml` has a `[tool.conventions]` table. It reads
   the table into a frozen `Config`, applies the defaults, and raises `ConfigError` on
   a missing `package`, an unknown key or a value of the wrong type. `cli.main` prints
   the error and exits with code 2.
3. The check's `main(config, argv)` receives the `Config` and the remaining arguments,
   such as the files that a hook passes. It prints one line per problem and a count,
   and returns 0 when nothing is flagged and 1 otherwise. `cli.main` returns that code.

Nothing reads the configuration at import, so a check's functions are tested with a
`Config` built in the test, on a temporary repository.

## Where the checks run

The same checks run in three places. `prek.toml` runs each of them as a local hook,
`uv run conv check <name>`, on a commit and in `just check`; CI runs `just check` and
`just test`. `conv check handoff` is the exception: it is run by hand on a handoff
before its round starts.
