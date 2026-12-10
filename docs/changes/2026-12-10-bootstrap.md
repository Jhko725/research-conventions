---
type: change
status: landed
updated: 2026-12-11
sources:
  - "../plans/2026-12-10-bootstrap.md"
---

# Change: `bootstrap`

## Summary

The branch creates the package `conventions`: the checks of code and documents that
Joon's research repositories carried as separate copies, ported once, configured by a
`[tool.conventions]` table, tested in one place and run by the command `conv`. It also
gives this repository its Claude configuration and its documents, and runs every check
on the repository itself.

## Design

The decisions are Joon's of 2026-12-10 unless a marker says otherwise. The plan,
[`../plans/2026-12-10-bootstrap.md`](../plans/2026-12-10-bootstrap.md), numbers the
assumptions A1 to A12, and this section gives each its standing.

**Delivery and license.** One public repository holds the package, and the shared Claude
files will be synced into each adopter
([ADR-0001](../decisions/0001-delivery.md)). The package is under GPL-3.0-or-later, and
the files that it will sync are under MIT
([ADR-0002](../decisions/0002-license-split.md)). Both can be undone before the first
tag and are costly after it.

**Rules of one repository are data.** A fact about one adopter is a key of
`[tool.conventions]`, and a check that needs code stays in its repository as a local
hook. The alternative was a plugin interface, which would be an interface to keep stable
across four pinned versions for one user. The keys are listed in
[`../coding-standards.md`](../coding-standards.md) § Configuration.

**The assumptions of the plan.**

- A1, four rounds, of which this branch is the first: decided.
- A2, the module layout of `src/conventions/`: one module per check under `checks/`,
  with `config.py`, `cli.py`, `markdown.py`, `bibliography.py` and `test_index.py`
  beside them [unconfirmed].
- A3, the command grammar `conv check <name> [arguments]`, `conv references` and
  `conv test-index` [unconfirmed].
- A4, the key names of `[tool.conventions]`, with the table `namedtuple`: decided.
- A5, the two optional settings of the `NamedTuple` rule: decided.
- A6, the built-in document types: not confirmed, and marked in the coding standards.
- A7, plans stay under the spelling check: decided.
- A8, the list of old-format documents is not ported: decided.
- A9, the italic-label rule is ported for every repository: not confirmed, and marked
  in the coding standards.
- A10, `docs/verification.md` is not written, because the package makes no numerical
  claim [unconfirmed].
- A11, the implementing session commits `uv.lock`: done in unit 1, the only unit that
  changed a dependency.
- A12, Joon confirms with his employer that he may publish the code before the first
  tag: his task. The branch creates no tag.

**Decisions taken during the run.** Joon took each of these on 2026-12-10 or
2026-12-11, after a stop of the run.

- The generated references page names `conv references` and `conv check references` in
  its header, and the message for a stale page says to run `conv references`. The plan
  expected the check to pass on an adopter's committed page before regeneration. It
  cannot, since the header differs, so an adopter regenerates its page once at
  adoption. The rejected alternative kept the header of the source, which names scripts
  that adoption deletes.
- A `doc-types` entry with empty `headings` leaves its type without required headings,
  for a new type and for a built-in one. The rejected reading stored an empty form,
  which rule 8 of the document check could never match with a template.
- The comments, docstrings and documents of this repository describe this repository.
  They name no ADR, branch, function or section of another repository. The source line
  of a ported file stays, as rule R1 requires.
- The spelling check keeps the s in a word derived from a verb of its exception list,
  such as "advisable" from "advise". The source check flagged every word in `-isable`
  and `-isation`.
- The built-in skip list of the spelling check no longer names the directories `icon`
  and `third_party`, which no cloned source has.
- The ruff settings of this repository drop the notebook lines, the `F722` ignore and
  the banned import of `jax.scipy.linalg.expm`, since the repository has no notebook
  and no JAX.
- Rule 6 of the document check lives in `checks/adr.py`. With every check turned on
  here, `checks/docs.py` had 667 lines, over the limit of 600 that
  `conv check docstrings` sets for a module under `src`. The rejected alternatives were
  to move the tables of built-in types, which the plan keeps in `docs.py`, and to raise
  the limit, which would change the rule for every adopter.

**Adaptations of the ported checks, by file.** Every check takes the `Config` as an
argument and is registered in `cli.py`; the items below are what changed beyond that.

- `checks/containers.py` and `checks/docstrings.py`: a clean path equal to `src` counts
  as under `src`. The source matched only paths that start with `src/`, so the default
  `clean` would have scanned nothing. Paths given as arguments resolve against the
  working directory.
- `checks/containers.py`: the `NamedTuple` rule reads the `namedtuple` keys and has one
  report text per condition.
- `checks/spelling.py`: `plans` and one adopter's directory leave the skip list, and
  `Config.skip` joins it.
- `checks/dependencies.py`: the directory rules come from `Config.import_rules`. The
  empty table of allowed undeclared imports is dropped, since no key holds it.
- `checks/tests.py` and `test_index.py`: the package name comes from `Config.package`,
  and the marker kind `auto` is dropped.
- `checks/docs.py`: `doc_type_tables` merges `Config.doc_types` over the built-in
  tables, and rules 1, 2 and 8 read the merged tables.
- `bibliography.py` and `checks/references.py`: the header of the page names the
  package from `Config.package`, and the check imports the generator.
- `checks/changes.py`: the base is `origin/<base>` from `Config.base`, and the list of
  old-format documents is gone. `main` changes into the root before it runs git, because
  git names files relative to the root, and a run from a subdirectory would otherwise
  find no document and pass.
- `checks/handoff.py`: the root and the package come from `Config`. It needs `git` and
  `just` on the path, and `uv run` provides `just` from the `dev` group.

**Tests of an earlier unit changed later.** Unit 2 changed one line of
`tests/test_cli.py`: the test of an unknown check name replaces the registry, because
it had assumed an empty one.

## Bugs fixed

- The spelling check flagged American words that end in `-isable` or `-isation` and
  derive from a verb whose `-ise` is correct, such as "advisable", "revisable" and
  "improvisation". The check now reads its exception list for these suffixes too
  (`374ab9f`).
- `conv check changes`, run from a subdirectory, found no change document and printed
  `0 problem(s)`. The check now runs in the repository root (`0057dde`).

## Tests

`uv run just test` runs the one tier. On the last commit of the branch it gives
`86 passed`: 4 in `test_cli.py`, 9 in `test_config.py`, 7 in `test_containers.py`, 7 in
`test_docstrings.py`, 7 in `test_spelling.py`, 10 in `test_dependencies.py`, 9 in
`test_tests.py`, 7 in `test_md_math.py`, 12 in `test_docs.py`, 2 in
`test_references.py`, 6 in `test_changes.py` and 6 in `test_handoff.py`. Each check has
a test that plants a violation of each of its rules in a temporary repository, and the
tests ported from the sources run against a `Config` built in the test.

`uv run just check` exits 0. Its 16 hooks pass, and the type check prints
`All checks passed!`.

The parity runs compare this package with the source scripts. Each ran the package
inside a scratch copy of a source at the commit that the plan names, with the parity
table of the plan appended to the copy's `pyproject.toml`.

| Source | Command | Tail |
|---|---|---|
| `deep_isochron`, `master` | `conv check containers` | `0 problem(s)` |
| `deep_isochron`, `master` | `conv check docstrings` on the Python files | `0 problem(s)` |
| `deep_isochron`, `master` | `conv check spelling` on the text files | `0 problem(s)` |
| `deep_isochron`, `test-scope` | `conv check tests` | `0 problem(s)` |
| `deep_isochron`, `test-scope` | `conv test-index`, counted in lines | `313` |
| `deep_isochron`, `master` | `conv check docs` | `72 document(s) checked, 0 problem(s)` |
| `deep_isochron`, `master` | `conv check md-math` on the Markdown files | `72 file(s) checked, 0 problem(s)` |
| `deep_isochron`, `master` | `conv references`, then `conv check references` | `all 89 cited keys resolve; no broken relative links` |
| UniversalForceReconstruction, `master` | `conv check docs` | `23 document(s) checked, 0 problem(s)` |
| `deep_isochron`, `test-scope` | `conv check changes` | `0 problem(s)` |
| `deep_isochron`, `master` | `conv check changes` | `` `HEAD` is on `origin/master`: no branch under review `` |

One tail differs from the plan. `conv check references` fails on the committed page of
`deep_isochron` until `conv references` has regenerated it, because the header changed
(*Design*). The regeneration changes the header paragraph and the `updated` field of
that page, and no entry. Every run of the table was repeated on the last code commit
of the branch, `8746963`.

## Open issues

- `.claude/rules/working-rules.md` names `.claude/rules/repo.md`, which does not exist.
  Round 2 creates the local addendum.
- The `.claude/` files of this repository are under the GPL until round 2 gives the
  synced files their MIT license.
- `conv check dependencies` has no comparison on a source. It reads the installed
  distributions, and no source was synced. Its evidence is its 10 tests.
- A `doc-types` entry keyed `design` changes the statuses of `design` and not the
  headings of `design/method`, because the forms of a design document are keyed
  `design/<kind>`. Joon keeps the question open; round 2 moves the forms to a data file.
- `in_scope` is written twice, in `checks/containers.py` and `checks/docstrings.py`, as
  in the sources.
- The checks hold fixed names that are not keys: the scanned directories of the
  dependencies check (`src`, `tests`, `scripts`), the scope of the references check, the
  limit of 600 lines per module, and the decorator kinds of the test index. The
  container check and the header form of docstrings assume JAX research code. A key for
  any of them is a change to the table of the plan.
- `conv check handoff` flags 4 mentions in the plan against the last commit:
  `docs/verification.md` (A10) and `.claude/rules/repo.md`, three times. The plan is
  frozen, and both files are absent by decision.
- The docstring of `checks/changes.py` says that the *Thoughts* and *Modifications*
  columns are Joon's. Round 2 decides whether a synced text names him.
- `CONTEXT_FLUX_NO` was not cloned in this round, so nothing here was compared with it.
- The branch has no tag, and CI has not run: the workflow runs on a push to `main` and
  on a pull request.

## Review notes

### Round 1: from `f37b564`

| Change | Thoughts | Modifications |
|---|---|---|
| `docs/plans/2026-12-10-bootstrap.md` — Unit 0: the handoff of round 1, committed verbatim under a frontmatter block with `status: planned`. Unit 6: the status becomes `executed`. | | |
| `.github/workflows/ci.yml` — Unit 1: one job that checks out with full history, installs Python 3.13 with `uv`, and runs `just check "uvx ty@latest"` and `just test` on a push to `main` and on a pull request. | | |
| `.gitignore` — Unit 1: the virtual environment, the caches and the build output. | | |
| `.python-version` — Unit 1: Python 3.13. | | |
| `LICENSE` — Unit 1: the GNU General Public License, version 3. | | |
| `README.md` — Unit 1: what the package is, how an adopter pins it by a git tag and adds the table, and the recipes of the `justfile`. | | |
| `pyproject.toml` — Unit 1: the project, its three dependencies, the command `conv`, the `dev` group, the ruff, pytest and codespell settings, and the table `[tool.conventions]` with `package` and `base = "main"`. `952c073`: ruff comments that named other repositories reworded, and the banned import of `jax.scipy.linalg.expm` removed. `c9425e6`: the notebook lines and the `F722` ignore of ruff removed. | | |
| `uv.lock` — Unit 1: the locked environment. | | |
| `justfile` — Unit 1: the recipes `default`, `setup`, `check`, `test` and `pending`. Unit 5: the recipes `references` and `test-index`. | | |
| `prek.toml` — Unit 1: the builtin, ruff and codespell hooks. Unit 5: one local hook per check of the package, each `uv run conv check <name>`. | | |
| `src/conventions/__init__.py` — Unit 1: the package docstring. | | |
| `src/conventions/config.py` — Unit 1: `Config`, `ImportRule`, `NamedTupleRule`, `DocType`, `ConfigError` and `load`, which finds the root and reads the table. `5d752cc`: the example table of the docstring names no adopter. | | |
| `src/conventions/cli.py` — Unit 1: `conv` with the registries `CHECKS` and `COMMANDS`. Units 2 to 4: the registrations of the ported checks and of the commands `references` and `test-index`. | | |
| `src/conventions/markdown.py` — Unit 1: the Markdown section tree, ported unchanged. | | |
| `src/conventions/checks/__init__.py` — Unit 1: the docstring of the subpackage of checks. | | |
| `src/conventions/checks/containers.py` — Unit 2: the container check, with the clean scope from `Config.clean` and the `NamedTuple` rule from the `namedtuple` keys. `952c073`: the docstring states the rule itself. | | |
| `src/conventions/checks/docstrings.py` — Unit 2: the docstring check, with the clean scope from `Config.clean`. `952c073`: the docstring states the rule itself. | | |
| `src/conventions/checks/spelling.py` — Unit 2: the `-ise` family check, with `plans` and one adopter's directory left out of the skip list and `Config.skip` added to it. `374ab9f`: a word derived from a verb of the exception list keeps its s. `c9425e6`: `icon` and `third_party` dropped from the skip list. | | |
| `src/conventions/checks/dependencies.py` — Unit 2: the dependency check, with the package name from `Config.package` and the directory rules from `Config.import_rules`. | | |
| `src/conventions/checks/tests.py` — Unit 2: the check of the `protects` marker and the private imports, with the package name from `Config.package`. | | |
| `src/conventions/test_index.py` — Unit 2: the command `conv test-index`, without the `auto` marker kind. | | |
| `tests/helpers.py` — Unit 2: the empty `PRIVATE_IMPORTS`. | | |
| `tests/test_cli.py` — Unit 1: the exit codes of `conv`. Unit 2: the unknown-name test replaces the registry instead of adding to it. | | |
| `tests/test_config.py` — Unit 1: the defaults, the errors and the root search of `load`. | | |
| `tests/test_containers.py` — Unit 2: a planted violation of each rule, a clean file, and the three states of the `NamedTuple` rule. | | |
| `tests/test_docstrings.py` — Unit 2: a planted violation of each rule and a clean file. | | |
| `tests/test_spelling.py` — Unit 2: a planted violation of each family and a clean file. `374ab9f`: the derived words of an excepted verb pass. | | |
| `tests/test_dependencies.py` — Unit 2: the two ported tests of the directory rules, on a `Config` built in the test. `952c073`: the rule labels are plain names. | | |
| `tests/test_tests.py` — Unit 2: the four ported tests of the test index and the test check. | | |
| `src/conventions/checks/md_math.py` — Unit 3: the math and frontmatter check, with its paths from `Config.root`. | | |
| `src/conventions/checks/docs.py` — Unit 3: the document check, with the built-in types merged with `Config.doc_types` by `doc_type_tables`. After unit 4: rule 6 moves to `adr.py`, which brings the module from 667 lines to 511, under the limit of `conv check docstrings`. | | |
| `src/conventions/checks/adr.py` — After unit 4: rule 6 of the document check, the agreement of an ADR with its successor and the index, moved from `docs.py` with its report texts unchanged. | | |
| `src/conventions/bibliography.py` — Unit 3: the generator of `docs/references.md`, run as `conv references`. | | |
| `src/conventions/checks/references.py` — Unit 3: the citation and link check, with its scope from `Config.package`, importing `conventions.bibliography`. After unit 4: the example citations of the docstring carry the marker `references:ignore`, since this repository's bibliography does not hold them. | | |
| `tests/test_md_math.py` — Unit 3: one test per rule of the math check. | | |
| `tests/test_docs.py` — Unit 3: one planted violation per rule of the document check, and the two kinds of `doc-types` entry. | | |
| `tests/test_references.py` — Unit 3: the two ported tests of entries with and without a `key` field. | | |
| `src/conventions/checks/changes.py` — Unit 4: the rounds check, with the base branch from `Config.base` and without the list of old-format documents. | | |
| `src/conventions/checks/handoff.py` — Unit 4: the handoff check, with the root and the package from `Config`. | | |
| `tests/test_changes.py` — Unit 4: the ported review-commit test and the rounds check on a temporary repository with an `origin` remote. | | |
| `tests/test_handoff.py` — Unit 4: the four ported handoff tests. | | |
| `CLAUDE.md` — Unit 5: the session protocol and the repository facts. | | |
| `.claude/settings.json` — Unit 5: the hook that blocks a history rewrite, for every session. | | |
| `.claude/hooks/block_history_rewrite.py` — Unit 5: the hook that blocks a rebase, a force-push and the amend of a pushed commit, ported with its source line. | | |
| `.claude/hooks/block_push.py` — Unit 5: the hook that blocks `git push` while the implementer runs, ported with its source line. | | |
| `.claude/rules/working-rules.md` — Unit 5: Joon's working rules, the text he approved on 2026-12-10. | | |
| `.claude/rules/python.md` — Unit 5: the rules for Python code, with the jit rule of 2026-12-03 and a section *Tests*. | | |
| `.claude/agents/implementer.md` — Unit 5: the agent that implements one commit of a handoff and does not push. | | |
| `.claude/agents/test-reviewer.md` — Unit 5: the agent that returns one verdict per test and changes no file. | | |
| `docs/document-conventions.md` — Unit 5: the kinds of document, their forms, and the checks that enforce them. | | |
| `docs/coding-standards.md` — Unit 5: rules R1 to R7, the tier, the keys of `[tool.conventions]`, and the table of checks. | | |
| `docs/architecture.md` — Unit 5: the module map and the path of one `conv check` call. | | |
| `docs/roadmap.md` — Unit 5: the four rounds, the adoption order, and an empty *Done* ledger. Unit 6: units 1 to 5 appended to the *Done* ledger. | | |
| `docs/glossary.md` — Unit 5: the terms adopter, check, hook, clean scope, parity table, round and review commit. | | |
| `docs/findings.md` — Unit 5: finding 1, the copies that disagreed on spell-checking plans. | | |
| `docs/references.bib` — Unit 5: the empty bibliography. | | |
| `docs/references.md` — Unit 5: the page generated from the empty bibliography by `conv references`. | | |
| `docs/index.md` — Unit 5: every document with its status. Unit 6: the two ADRs under *In force*, and the statuses of the plan and of this document. | | |
| `docs/changes/2026-12-10-bootstrap.md` — Unit 5: this document, with round 1 of *Review notes*. Unit 6: *Design*, *Bugs fixed*, *Tests* and *Open issues*, and the status `landed`. | | |
| `docs/decisions/0001-delivery.md` — Unit 6: ADR-0001, the checks ship as a public package and shared files are synced. | | |
| `docs/decisions/0002-license-split.md` — Unit 6: ADR-0002, the GPL for the package and MIT for the files it syncs. | | |
