---
type: reference
status: current
updated: 2026-12-10
sources:
  - "The plan of round 1, plans/2026-12-10-bootstrap.md, section 5 and unit 5, item 8"
---

# Coding standards

This document says where this repository enforces the conventions for code, tests and
docstrings, and which checks stand in for prose. The conventions themselves, with the
reasoning behind them, are in the `code-conventions` skill, and the working rules are
in `.claude/rules/`; the conventions for the documents under `docs/` are in
[`document-conventions.md`](document-conventions.md). Read this document when a task
touches a check, the table `[tool.conventions]` or the tests.

## Rules

The package holds checks that several repositories run, so its own code follows seven
rules. The first six are about where a fact lives and how a check reads it; the
seventh is the test rule, stated in § Tests.

1. **Copied files name their source.** A module ported from a source repository opens
   with one comment line giving the repository, the path and the commit.
2. **A check reads; a test executes.** A check reads text or syntax of the repository it
   runs in and never imports that repository's package.
3. **No check holds a fact about one repository.** A package name, a directory, a list
   of file names or a rule that applies to one adopter is a field of `Config`, read from
   `[tool.conventions]`. A module-level constant holds only what is the same for every
   adopter.
4. **Nothing reads the configuration at import.** A check's functions take the `Config`
   as an argument. Only `main` loads it.
5. **The repository root is the nearest directory, from the working directory upward,
   whose `pyproject.toml` has a `[tool.conventions]` table.** Without one, `conv` exits
   with code 2 and names the missing table.
6. **American English** in code, identifiers, docstrings and documents.
7. **The test rule.** A test stays when it pins something that this repository's code
   could get wrong, asserts at a contract against an expected value from an independent
   source, and no other test pins the same thing. A test of a raise carries
   `@pytest.mark.protects("<reason>")`.

A repository with a rule that needs code, rather than a value in its table, keeps that
check in its own tree as a local hook. The package has no interface for plugging such
checks in.

## Tiers and commands

The commands are the recipes of the `justfile` (`uv run just --list`), and CI runs the
same recipes. The suite has one tier: it takes seconds, so every test runs every time.

| Purpose | Recipe |
|---|---|
| The tests, while editing | `just test <test files of the touched modules> -q` |
| The tests, once at the end | `just test` |
| Every hook, then types | `just check`: the `prek` hooks on every tracked file, then `ty check src`, clean, with no `# ty: ignore` |
| The open decisions | `just pending`: every unconfirmed marker under `docs/` |
| The bibliography page | `just references`: `conv references` |
| The test index | `just test-index`: `conv test-index` |

Read the baseline before editing rather than running the full suite to discover what is
already red: the branch change document's *Tests* and *Open issues*, and any pinned
`xfail`.

## Tests

A test stays in the suite when three things hold:

1. It pins something that this repository's code could get wrong.
2. It asserts at a contract, against an expected value from an independent source.
3. No other test pins the same thing.

The reasoning is in the `code-conventions` skill, section 6. What the three conditions
mean here:

- **A third party is not ours to test.** A test does not assert on the behavior of
  `markdown-it-py`, `bibtexparser`, PyYAML, git or the standard library.
- **A raise is tested when it protects a result.** The `ConfigError` on an unknown key
  of `[tool.conventions]` keeps a misspelled key from being ignored with its rule. A
  raise that only gives a caller a clearer message for a bad argument has no test.
  Every test that uses `pytest.raises` carries `@pytest.mark.protects("<reason>")`, and
  the reason says what goes wrong without the raise.
- **A check is tested on a planted violation.** A rule of a check has a test that
  writes a file breaking it into a temporary repository and reads the report, and the
  check has one test that a clean file passes.
- **Shapes and smoke.** No test only checks a shape or that a call returns.
- **Private names.** A test imports no private name of the package and nothing from a
  private module of it. An exception is an entry of `PRIVATE_IMPORTS` in
  `tests/helpers.py` with its reason, and it is removed when the reason ends.

Two parts of the rule are checked by `conv check tests`: the marker on a test that uses
`pytest.raises`, and the private imports. The rest needs judgment. The agent
`.claude/agents/test-reviewer.md` reads test files against the rule and returns one
verdict per test. It changes nothing. The orchestrator runs it at the end of each
implementation round, on the tests that the round added or changed, and
`uv run just test-index` prints the list of every test that the agent reads beside
them. How long a test may take is a matter for review.

## Configuration

Each repository states its facts in the table `[tool.conventions]` of its
`pyproject.toml`, and `conventions.config.load` reads it into a `Config`. A key is
written with hyphens and becomes the field of the same name with underscores. An
unknown key, at any depth, is an error, so that a misspelled key cannot be ignored.

| Key | Type | Default | Read by |
|---|---|---|---|
| `package` | string | required | every check that names `src/<package>` |
| `base` | string | `"master"` | the rounds check, as `origin/<base>` |
| `clean` | list of paths | `["src", "tests", "scripts"]` | containers, docstrings |
| `skip` | list of directory names | `[]` | spelling, added to its built-in list |
| `namedtuple.allowed-suffix` | string | unset | containers |
| `namedtuple.banned-under` | list of paths | `[]` | containers |
| `import-rules` | array of tables | `[]` | dependencies |
| `doc-types.<type>` | table | none | documents |

This repository sets `package = "conventions"` and `base = "main"`, and leaves every
other key at its default.

- **`namedtuple`.** A `NamedTuple` is flagged when it lies under a path of
  `banned-under`, or when `allowed-suffix` is set and its name does not end in it. With
  neither set, nothing is flagged.
- **`import-rules`.** An entry has `directory` (a subpackage of the package),
  `subpackage` (the subpackage it must not import, or `""`), `libraries` (a list of
  top-level packages it must not import) and `reason` (the report text, with `{name}`
  for the imported name).
- **`doc-types`.** An entry `doc-types.<type>` has `statuses` (a list) and `headings` (a
  list of heading lines, which may be empty). It adds a type, or replaces both the
  statuses and the headings of a built-in type. An entry with empty `headings` leaves
  its type without required headings, for a new type and a built-in one alike.
- **The built-in document types** are architecture, roadmap, glossary, findings,
  verification, reference, index, paper, design, decision, change, guide, experiment,
  plan and review, with the statuses and headings of
  [`document-conventions.md`](document-conventions.md) [unconfirmed]. The types
  `dataset` and `format` are not built in, because the repositories that use them give
  them different headings; such a repository defines them in its table.
- **A form of `design` is out of reach of a `doc-types` entry.** The required headings
  of a design document are keyed by its form, `design/<kind>`, so an entry keyed
  `design` replaces the statuses of the type and cannot change the headings of
  `design/method`. The limit is recorded and not yet fixed.

## Checks

The configuration of the third-party tools lives in `pyproject.toml`, in
`[tool.codespell]`, in the `banned-api` table with `TID251` in ruff's `select`, and in
`[tool.ruff.lint.mccabe]`, with a comment there on each non-obvious setting. The hooks
are in `prek.toml`, where every check of the package runs as a local hook on this
repository. This section says what each check is for; the files have the current
values.

| Rule | Check | Runs in |
|---|---|---|
| American English, irregulars and typos | `codespell` | `prek`, CI |
| American English, the productive `-ise`, `-isation`, `-isable` and `-yse` families | `conv check spelling` | `prek`, CI |
| `copy.replace` rather than `dataclasses.replace` (this project's floor is Python 3.13) | ruff `TID251` banned-api | `prek`, CI |
| the documents: both Markdown previews and the frontmatter | `conv check md-math`; [`document-conventions.md`](document-conventions.md) | `prek`, CI |
| the documents: every citation resolves to `references.bib`, every relative link resolves, no italic provenance label under `docs/design`, and `references.md` equals the page generated from `references.bib` | `conv check references` | `prek`, CI |
| the documents: closed vocabularies of `type` and `status`, required headings, the index, the ledger's order, the architecture's module map, superseded ADRs, no unconfirmed decision in a settled document, the templates | `conv check docs`; [`document-conventions.md`](document-conventions.md) § Checks | `prek`, CI |
| each round of *Review notes* in a change document covers exactly the files changed in its range, and a closed round is not edited | `conv check changes` | `prek`, CI |
| a docstring on every public module, class, method and function | ruff `D100`–`D103` | `prek`, CI |
| `**Arguments:**`, `**Returns:**`, `**Raises:**`, `**Attributes:**` each on its own line with a blank line after; a docstring on every `_`-prefixed function and class in the clean paths under `src/` (dunders exempt), since ruff's `D103` skips them; no module under `src/` over 600 lines; no docstring that opens with a numbered plan label | `conv check docstrings` | `prek`, CI |
| no invalid escape such as `\Phi` in a docstring that is not raw (Python only warns) | ruff `W605` | `prek`, CI |
| no function with more than 8 decision points, so that a function is split before it reaches review (ruff's default is 10) | ruff `C901`, `max-complexity = 8` | `prek`, CI |
| the container rule: no `Array` field in a frozen dataclass or in a static field, and no `NamedTuple` that the `namedtuple` keys forbid | `conv check containers` | `prek`, CI |
| every imported package is declared in `pyproject.toml`; the package imports nothing from `scripts`, `notebooks` or `tests`; no directory imports what an entry of `import-rules` forbids | `conv check dependencies` | `prek`, CI |
| a `protects` marker with a reason on every test that uses `pytest.raises`; no private name or private module of the package imported outside `PRIVATE_IMPORTS` | `conv check tests` | `prek`, CI |
| no merge-conflict marker left in any file, in or out of a merge | `check-merge-conflict --assume-in-merge` | `prek`, CI |
| no `# ty: ignore` under `src/` | `! grep -rn 'ty: ignore' src` (ty itself honors the comments) | `just check`, CI |
| a handoff names files, lines, recipes and tests that exist | `conv check handoff <document>` | by hand |

**Two spelling checks, because one tool cannot do both jobs.** `codespell` is a
British-to-American word list: the right shape for irregulars and for typos. It is the
wrong shape for the vocabulary of research code, because `-ise` is productive
morphology and no list ships every verb that it forms. `conv check spelling` inverts
the problem. It applies the rule (`-ise`, `-isation`, `-isable` and `-yse` take a `z`)
and keeps the exception list, which is the part that is closed: the words where `-ise`
is also correct in American English, from `advertise` to `otherwise`. A word derived
from a verb of that list keeps its s, so "advisable" and "improvisation" pass; the
check it was ported from flagged them. The plural suffix `-yses` is left out of the
rule on purpose, since it is also the plural of `-ysis` (*the analyses*, which is
correct).

**The trees that the spelling check skips** are its built-in list (`.git`, `.venv`,
`node_modules`, `__pycache__`, `notebooks` and `changes`) and the directory names of
`skip`. The built-in list names no directory of a single repository. `docs/plans` is
read like any other document.

**`docs/changes/` is skipped on purpose.** A landed change document is a record of what
was said, and its *Review notes* table holds Joon's words verbatim, typos included.
Several lines may quote a spelling as the thing that was fixed, so correcting them
would destroy the history they exist to carry. A quotation elsewhere keeps its source's
spelling even when that spelling is British; its line then carries
`<!-- codespell:ignore: cited quotation -->`. Both checks honor that marker, and
`spelling:ignore` as well.

**The bibliography page is generated.** The header of `docs/references.md` names its
generator, `conv references`, and its check, `conv check references`. When the page
differs from the generator's output, the check says to run `conv references`. In an
adopter whose page came from an earlier generator, adoption regenerates the page once.

**The italic provenance labels** `*cited*`, `*deduced*` and `*secondary*` are refused
under `docs/design` in every repository that runs `conv check references`
[unconfirmed].

## Docstrings

A docstring is read in an editor hover or at the top of a file, so it is short, and it
tells the reader what the code is for and how it is shaped, not why it was chosen. The
reasoning lives in the ADRs and the design documents, and a docstring cites them. The
prose rules are the `clear-prose` skill's; this section gives the shape.

**The module docstring is the map.** Its first sentence says what the module provides.
A paragraph then gives the design at the level a reader needs to navigate the file: the
public objects, how they relate, and the invariants that span several functions. For a
check, it lists the rules the check enforces and ends with its usage line. A module
docstring is as long as that map needs; the module docstring of a check is the full
statement of its rules, which this document and the document conventions only name.

**A function docstring is the contract.** It opens with one sentence saying what the
function computes or does, in the active voice with the function as the actor, and then
carries everything the caller needs for that call, in the equinox form: `**Arguments:**`,
one bullet per argument; `**Returns:**`; `**Raises:**` when the function raises on its
own. Each header stands on its own line, followed by a blank line and then the bullets
or the paragraph, as diffrax writes them (`conv check docstrings`); a one-argument
function whose opening sentence names its argument needs no `**Arguments:**` list.

**A class docstring** opens the same way and documents the fields in an
`**Attributes:**` list, as diffrax does, or in an attribute docstring under each field.

A test's docstring is one sentence: the property it pins down, and the oracle or fixture
it is checked against.

Every module, class, function and method has a docstring: the public ones by ruff
`D100`–`D103`, the `_`-prefixed ones under `src/` by `conv check docstrings`, since
ruff skips them. The same check bounds a module under `src/` at 600 lines, so that the
signal to split a module comes before it is hard to grasp at once.
