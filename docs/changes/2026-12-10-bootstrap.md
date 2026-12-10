---
type: change
status: in-progress
updated: 2026-12-10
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

Unit 6 writes this section.

## Bugs fixed

Unit 6 writes this section.

## Tests

Unit 6 writes this section.

## Open issues

Unit 6 writes this section.

## Review notes

### Round 1: from `f37b564`

| Change | Thoughts | Modifications |
|---|---|---|
| `docs/plans/2026-12-10-bootstrap.md` — Unit 0: the handoff of round 1, committed verbatim under a frontmatter block with `status: planned`. | | |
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
| `docs/roadmap.md` — Unit 5: the four rounds, the adoption order, and an empty *Done* ledger. | | |
| `docs/glossary.md` — Unit 5: the terms adopter, check, hook, clean scope, parity table, round and review commit. | | |
| `docs/findings.md` — Unit 5: finding 1, the copies that disagreed on spell-checking plans. | | |
| `docs/references.bib` — Unit 5: the empty bibliography. | | |
| `docs/references.md` — Unit 5: the page generated from the empty bibliography by `conv references`. | | |
| `docs/index.md` — Unit 5: every document with its status. | | |
| `docs/changes/2026-12-10-bootstrap.md` — Unit 5: this document, with round 1 of *Review notes*. | | |
