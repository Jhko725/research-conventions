---
type: plan
status: executed
updated: 2026-12-10
sources:
  - "Project document claude/bootstrap-handoff-2026-12-10.md"
---

# Handoff: `bootstrap` of `research-conventions`

## 1. Header

**Goal.** Create the package `conventions`: the check scripts that four repositories carry as hand-made copies, ported once from their latest versions, configured by a `[tool.conventions]` table, tested in one place, and run by the command `conv`.

Implement with `orchestrate-implementation`.

- **Date:** 2026-12-10. Second revision: Joon confirmed A1, A4, A5, A7 and A8, and renamed the key `named-tuple` to `namedtuple`. Third revision: this repository's default branch is `main`.
- **Design settled by:** Joon, in the planning chat of 2026-12-10 in the Project "Increasing producticity / automatizing my workflow". Section 2 lists what the writer assumed without his decision.
- **Repository:** `Jhko725/research-conventions`, public. It does not exist yet. Joon creates it before the run (section 4).
- **Branch:** `bootstrap`, created from `main` at Joon's initial commit. The four source repositories keep their own branch names, which section 1 gives.
- **This is round 1 of four.** Section 11 names the later rounds. Their features are out of scope here.
- **Sources,** all read-only. Every path written `<prefix>:<path>` is a path in the source at the commit given, and every line number refers to that commit. Confirm each by grep before editing.

| Prefix | Repository | Commit | What it supplies |
|---|---|---|---|
| `iso:` | `Jhko725/deep_isochron`, `master` | `3fc18c0` | the document and process checks, the hooks, `CLAUDE.md` |
| `iso-ts:` | `Jhko725/deep_isochron`, `test-scope` | `c5f3e5a` | the test rule, its check, its agent, the `review` document type |
| `ufr:` | `Jhko725/UniversalForceReconstruction`, `master` | `37736a5` | the code checks that read a clean scope, the implementer agent |
| `ufr-ff:` | `Jhko725/UniversalForceReconstruction`, `first-fit` | `63a97e8` | `check_dependencies.py` with directory rules |
| `sbx:` | `Jhko725/sandbox`, `master` | `4ac94f5` | `.claude/rules/python.md`, the CI workflow |

- A reason that this document does not give is a gap in this document. Do not fill it silently; follow section 9.

## 2. Out of scope and assumptions

### Out of scope

- **Syncing files into other repositories.** The command `conv sync`, the MIT license of synced files and the local addendum `.claude/rules/repo.md` belong to round 2.
- **Generated regions**, the generated `index.md`, the generated module tree, the `summary` frontmatter field, the fixer hook and the row skeletons of *Review notes*. They belong to round 3. This round keeps `index.md` and `architecture.md` written by hand, and keeps rule 8 of the document check.
- **`form` numbers and `conv migrate`.** They belong to round 4.
- **Every other repository.** No file of `sandbox`, `deep_isochron`, `UniversalForceReconstruction` or `CONTEXT_FLUX_NO` changes. They are cloned for reading and for the comparisons of section 6.
- **`literature-wiki`.** Joon decided on 2026-12-10 that it keeps its own rules.
- **The skills.** Their sources go to a private repository that Joon creates later.
- **Joon's global `~/.claude/CLAUDE.md`.** He replaces it himself once the four repositories have adopted the package.
- **`check_archive.py` and the glossary-dimension test of UniversalForceReconstruction.** They stay in that repository as local code.
- **Publishing to PyPI.** Adopters install the package from its git tag.

### Assumptions

Joon decided the items marked *decided*. The rest are the writer's, and each is recorded with an `[unconfirmed]` marker where the documents state it.

- **A1. The design is built in four rounds, and this handoff covers the first.** *Decided.* Joon agreed to the split and its order (section 11) on 2026-12-10. Each round is a reviewable set of units.
- **A2. The module layout of section 6, unit 1.** *Not confirmed.*
- **A3. The command grammar** `conv check <name> [arguments]`, `conv references` and `conv test-index`. *Not confirmed.*
- **A4. The key names of `[tool.conventions]`** in section 5. *Decided.* Joon read them on 2026-12-10 and changed one: the table is `namedtuple`, not `named-tuple`.
- **A5. The `NamedTuple` rule has two optional settings.** *Decided.* `deep_isochron` allows a `NamedTuple` only when its name ends in `Params`. UniversalForceReconstruction forbids one under `system/`. `sandbox` has no such rule. The package flags a `NamedTuple` when it lies under a `banned-under` path, or when `allowed-suffix` is set and the name does not end in it. With neither set, nothing is flagged.
- **A6. The built-in document types are those of `iso-ts:scripts/checks/check_docs.py`.** *Not confirmed.* They are architecture, roadmap, glossary, findings, verification, reference, index, paper, design, decision, change, guide, experiment, plan and review. The types `dataset` and `format` are defined by a repository in its table, because their headings differ between `sandbox` and UniversalForceReconstruction.
- **A7. `docs/plans/` stays under the spelling check.** *Decided* by Joon on 2026-11-25 for `deep_isochron` (`iso:docs/changes/2026-11-25-conventions-sync.md:58`), and on 2026-12-10 for every adopter. The copies in `sandbox` and UniversalForceReconstruction skip the directory, because they were ported before that decision reached them. The planning session ran the `deep_isochron` spelling check on the plans of `deep_isochron` and of `sandbox`, and both runs printed `0 problem(s)`.
- **A8. The list `OLD_FORMAT` is not ported.** *Decided.* All 26 documents that it names have `status: merged`, and the check already skips a merged document. With the list emptied, the check printed `0 problem(s)` on `iso-ts:`. Round 4 replaces the list with `form` numbers.
- **A9. The italic-label rule of `iso:scripts/checks/check_references.py:81-82` is ported for every repository.** *Not confirmed.* No document of `sandbox` or UniversalForceReconstruction uses an italic label.
- **A10. `docs/verification.md` is not written.** *Not confirmed.* The package makes no numerical claim.
- **A11. The implementing session regenerates and commits `uv.lock`** in each unit that changes a dependency.
- **A12. Joon confirms with his employer that he may publish the code** before the first public tag. *Decided* as his task. The run does not create a tag.

## 3. What the implementing session does

| # | Unit | Who |
|---|---|---|
| 0 | Create the branch, commit this handoff, confirm section 4 | Orchestrator, inline |
| 1 | Package skeleton, configuration, command, task runner, CI | Subagent, `opus` |
| 2 | Code checks: containers, docstrings, spelling, dependencies, tests | Subagent, `opus` |
| 3 | Document checks: math, documents, references | Subagent, `opus` |
| 4 | Process checks: change documents, handoffs | Subagent, `opus` |
| 5 | Claude configuration and the `docs/` tree | Subagent, `opus` |
| 6 | Documents of `bootstrap`; stop for Joon | Orchestrator |

Units 1 to 4 run before `.claude/agents/implementer.md` exists here. Their briefs carry the boundary and the stop rule of `ufr:.claude/agents/implementer.md` directly.

## 4. Before anything

- **Joon creates the repository first.** `Jhko725/research-conventions` is public, its default branch is `main`, and its one commit holds a `README.md` of one line. The run stops at unit 0 when `git ls-remote --heads origin main` prints nothing.
- **Push access.** Attach `Jhko725/research-conventions` with push access. Attach `Jhko725/UniversalForceReconstruction` for reading: it is private. The other three sources are public.
- **Save this handoff to disk** from the Project copy `claude/bootstrap-handoff-2026-12-10.md`. Unit 0 commits it verbatim as `docs/plans/2026-12-10-bootstrap.md`, under a frontmatter block with `type: plan`, `status: planned` and a `sources` item naming the Project path.
- **Clone the four sources** at the commits of section 1. `iso-ts:` and `ufr-ff:` are worktrees of the same two clones. The clones need history: `git fetch --depth=400 origin master` in each, since the rounds check reads commits.
- **Environment of a cloud session.** Two cores and 7 GB of memory. `uv` is present. `just`, `prek` and `ty` arrive with the `dev` group in unit 1. The package imports no JAX, so no platform variable is needed.
- **Never run `uv sync` in a source clone.** Their environments hold JAX and take minutes. The comparisons of section 6 run this repository's `conv` inside a scratch copy of a source, as `<this repository>/.venv/bin/conv`.
- **Skills for subagents:** `code-conventions` and `clear-prose`.
- **The parity tables.** A comparison appends one of these tables to the `pyproject.toml` of a scratch copy of the source. The scratch copy is never committed.

  For `iso:` and `iso-ts:`:

  ```toml
  [tool.conventions]
  package = "deep_isochron"
  skip = ["isochron2pbvp"]

  [tool.conventions.namedtuple]
  allowed-suffix = "Params"
  ```

  For `ufr:`: `package = "universalforcereconstruction"`, `skip = ["dissertation"]`, the `clean` list of `ufr:pyproject.toml:45-56`, `banned-under = ["src/universalforcereconstruction/system"]`, the two rules of `ufr:scripts/checks/check_dependencies.py:132` as `import-rules`, and the types `dataset` and `format` with the statuses and headings of `ufr:scripts/checks/check_docs.py` as `doc-types`.

## 5. Rule text

These rules are not yet written in this repository. Briefs carry them verbatim.

**R1. Copied files name their source.** A module ported from a source repository opens with one comment line giving the repository, the path and the commit.

**R2. A check reads; a test executes.** A check reads text or syntax of the repository it runs in and never imports that repository's package.

**R3. No check holds a fact about one repository.** A package name, a directory, a list of file names or a rule that applies to one adopter is a field of `Config`, read from `[tool.conventions]`. A module-level constant holds only what is the same for every adopter.

**R4. Nothing reads the configuration at import.** A check's functions take the `Config` as an argument. Only `main` loads it.

**R5. The repository root is the nearest directory, from the working directory upward, whose `pyproject.toml` has a `[tool.conventions]` table.** Without one, `conv` exits with code 2 and names the missing table.

**R6. American English** in code, identifiers, docstrings and documents.

**R7. The test rule,** as `iso-ts:docs/coding-standards.md` § Tests states it: a test stays when it pins something that this repository's code could get wrong, asserts at a contract against an expected value from an independent source, and no other test pins the same thing. A test of a raise carries `@pytest.mark.protects("<reason>")`.

**The table `[tool.conventions]`** (A4). Unit 1 implements exactly these keys, and an unknown key is an error, so that a misspelled key cannot be ignored. The field of `Config` for the `namedtuple` table is `namedtuple`.

| Key | Type | Default | Read by |
|---|---|---|---|
| `package` | string | required | every check that names `src/<package>` |
| `base` | string | `"master"` | the rounds check, as `origin/<base>` |
| `clean` | list of paths | `["src", "tests", "scripts"]` | containers, docstrings |
| `skip` | list of directory names | `[]` | spelling, added to its built-in list |
| `namedtuple.allowed-suffix` | string | unset | containers (A5) |
| `namedtuple.banned-under` | list of paths | `[]` | containers (A5) |
| `import-rules` | array of tables | `[]` | dependencies |
| `doc-types.<type>` | table | none | documents |

An entry of `import-rules` has `directory` (a subpackage of the package), `subpackage` (the subpackage it must not import, or `""`), `libraries` (a list of top-level packages it must not import) and `reason` (the report text, with `{name}` for the imported name). These are the four fields of `DirectoryRule` at `ufr-ff:scripts/checks/check_dependencies.py`.

An entry `doc-types.<type>` has `statuses` (a list) and `headings` (a list of heading lines, which may be empty). It adds a type, or replaces the statuses and headings of a built-in type.

**The working rules.** Unit 5 writes this text as `.claude/rules/working-rules.md`. Joon approved it on 2026-12-10.

```markdown
# Working rules

These are Joon's working rules, synced from `research-conventions`. This file is the
same in every repository that follows them; a rule specific to this repository is in
`.claude/rules/repo.md`. The reasoning behind the rules is in the `code-conventions`
skill. Load that skill before designing a module or contract, refactoring, or writing
a change document, and load the `clear-prose` skill before writing or revising a
document, docstring or commit message.

## Working together

- **IMPORTANT: while a design is under discussion, stay in discussion.** Propose,
  weigh options, refine wording. Edit files once Joon says to go.
- Work a review table to its end. A correction raised mid-round is appended to the
  table rather than jumped to.
- A mistake is a gap in the instructions. Name the line, check or skill that would
  have prevented it, and propose that edit.
- Facts are yours to find, decisions are Joon's: read the file, run the command or
  check the paper rather than asking.
- The review and the merge are Joon's. Claude does not propose skipping a review round
  or merging ahead of one.

## Before and after an edit

- Read what is already red first: the branch change document's *Tests* and *Open
  issues*, and any pinned `xfail`. Then run only the test files covering the modules
  you will touch, at the `dev` profile. The full tier runs once at the end, and its
  counts update that document.
- A failure in that baseline belongs to the branch that owns it. A new failure the
  baseline does not explain belongs to this change, unless a dependency or checker
  version moved, in which case re-check the record.
- A statement about the code cites `file:line` read this session, even when the same
  statement was true an hour ago.
- A check's outcome is stated only after the check has run on the code in question,
  with the tail of its output.
```

## 6. Units

### Unit 0: branch and plan

**Who.** Orchestrator, inline.

1. Confirm that `origin/main` exists and holds one commit. Create `bootstrap` from it.
2. Commit this handoff as `docs/plans/2026-12-10-bootstrap.md` (section 4).

**Evidence.** `git log --oneline origin/main..HEAD` prints one line.

### Unit 1: skeleton, configuration, command

**Goal.** Make `uv sync`, `conv`, `just check` and `just test` exist and pass on a package that has its configuration and no check yet.

**Model.** `opus`. The `Config` contract is design content: every later unit reads it.

**May change.** `pyproject.toml`, `uv.lock`, `.python-version`, `.gitignore`, `LICENSE`, `README.md`, `justfile`, `prek.toml`, `.github/workflows/ci.yml`, `src/conventions/__init__.py`, `src/conventions/config.py`, `src/conventions/cli.py`, `src/conventions/markdown.py`, `src/conventions/checks/__init__.py`, `tests/test_config.py`, `tests/test_cli.py`.

**Items.**

1. `pyproject.toml`: the project `conventions`, `requires-python = ">=3.13"`, built with `hatchling` from `src/conventions`. The dependencies are `pyyaml>=6.0`, `markdown-it-py>=3.0.0` and `bibtexparser>=2.1.0`, the three packages that the source checks import. `[project.scripts] conv = "conventions.cli:main"`. The license field is `GPL-3.0-or-later`. The `dev` group holds `prek>=0.2`, `pytest>=9.1.1`, `pytest-xdist>=3.8.0`, `rust-just>=1.59.0` and `ty>=0.0.88`. The ruff sections are those of `iso:pyproject.toml:42-81`, without the lines that name `isochron2pbvp`. The pytest section has `addopts = "-ra --import-mode=importlib --strict-markers"` and the marker `protects(reason)`. The codespell section has `builtin = "clear,en-GB_to_en-US"` and skips `*.lock` and `docs/changes`, the directory in the two spellings that `iso:pyproject.toml` uses. It does not skip `docs/plans` (A7). The table `[tool.conventions]` has `package = "conventions"` and `base = "main"`. The default of `base` stays `"master"`, the branch name of three of the four adopters.
2. `LICENSE`: the text of the GNU General Public License, version 3.
3. `src/conventions/markdown.py`: `iso:scripts/checks/markdown.py`, unchanged below its R1 line.
4. `src/conventions/config.py`: the frozen dataclasses `Config`, `ImportRule`, `NamedTupleRule` and `DocType`, the exception `ConfigError`, and `load(start: Path | None = None) -> Config`. The fields are the keys of section 5 plus `root: Path`. `load` follows R5, applies the defaults, and raises `ConfigError` for a missing `package`, an unknown key or a value of the wrong type. The built-in document types are not in this module; unit 3 adds them where the document check keeps them.
5. `src/conventions/cli.py`: `main(argv: list[str] | None = None) -> int` with the grammar of A3. A check registers under its name in one dictionary of this module, which is empty after this unit. `conv check` with an unknown name exits with code 2 and prints the registered names. A `ConfigError` exits with code 2 and prints its message.
6. `justfile`, with the recipes `default`, `setup` (`uv sync`, then `uv run prek install`), `check ty="uv run ty"` (the recipe at `iso:justfile:43`, three lines), `test *arguments` (`uv run pytest {{arguments}}`) and `pending` (the recipe `pending` of `iso:justfile`).
7. `prek.toml`: the `builtin`, ruff and codespell blocks of `iso:prek.toml:9-35`, without the top-level `exclude`. No local hook yet.
8. `.github/workflows/ci.yml` from `sbx:.github/workflows/ci.yml`: one job that checks out with `fetch-depth: 0`, installs Python 3.13 with `uv`, and runs `uv run just check "uvx ty@latest"` and `uv run just test`. It runs on a push to `main` and on a pull request. Drop the JAX lines.
9. `README.md`: what the package is, how an adopter pins it, and `uv run just --list`.
10. `uv.lock`.

**Evidence.**

- `uv sync` exits 0, and `uv run conv --help` prints a usage text that names `check`.
- `uv run conv check nothing; echo $?` ends in `2`.
- `uv run just test tests/test_config.py tests/test_cli.py -q` ends in `passed` with no failure. The tests include, by name or equivalent: the defaults of every optional key; an unknown key raises; a missing `package` raises; the root is found from a subdirectory; no table gives exit code 2; an `import-rules` entry and a `doc-types` entry load into their dataclasses.
- `uv run just check` exits 0, and its `ty` line reads `All checks passed!`.

**Decisions.** R3, R4, R5, A2, A3, A4. The license of the package is GPL-3.0-or-later (section 10).

### Unit 2: code checks

**Goal.** Port the five checks that read Python code, each reading its repository facts from `Config`.

**Model.** `opus`.

**May change.** `src/conventions/checks/{containers,docstrings,spelling,dependencies,tests}.py`, `src/conventions/test_index.py`, `src/conventions/cli.py` (registrations only), `tests/test_containers.py`, `tests/test_docstrings.py`, `tests/test_spelling.py`, `tests/test_dependencies.py`, `tests/test_tests.py`, `tests/helpers.py`. **Must not change:** `config.py`, unless a field of section 5 is missing from it, which is a stop.

**Items.**

1. `checks/containers.py` from `ufr:scripts/checks/check_containers.py`. The constants `ROOT`, `CLEAN` and `ROOTS` (`:38-50`) become `config.root` and `config.clean`. `NAMED_TUPLE_BANNED` (`:51`) and its test in `class_problems` become the rule of A5, with one report text for each of its two conditions. The text for the suffix condition is that of `iso:scripts/checks/check_containers.py:109-111`.
2. `checks/docstrings.py` from `ufr:scripts/checks/check_docstrings.py`. `CLEAN` and `PRIVATE_SCOPE` (`:45-52`) come from `config.clean`.
3. `checks/spelling.py` from `ufr:scripts/checks/check_spelling.py`. `SKIP_PARTS` (`:70`) loses `plans` (A7) and `dissertation`; `config.skip` is added to it at run time.
4. `checks/dependencies.py` from `ufr-ff:scripts/checks/check_dependencies.py`. `PACKAGE` (`:39`) is `config.package`. `UNIT_LIBRARIES` (`:41`) and `DIRECTORY_RULES` (`:133`) go; `config.import_rules` takes their place.
5. `checks/tests.py` from `iso-ts:scripts/checks/check_tests.py` and `test_index.py` from `iso-ts:scripts/checks/list_tests.py`. `PACKAGE` (`check_tests.py:49`) is `config.package`. `DECORATOR_KINDS` (`list_tests.py:36`) keeps `given`, `parametrize` and `slow` and drops `auto`, a marker of `deep_isochron` alone.
6. Register `containers`, `docstrings`, `spelling`, `dependencies` and `tests` with `conv check`, and `test-index` as a command. The `justfile` recipe for it is unit 5's.
7. Tests. Port `test_measurement_rule_flags_every_form_of_an_instruments_import` and `test_training_rule_flags_every_form_of_a_units_import` (`ufr-ff:tests/test_checks.py:91` and `:124`) against a `Config` built in the test. Port the four tests of `iso-ts:tests/test_checks.py:93-216` that cover the index and the test check. Add, for each of containers, docstrings and spelling, one test per rule that plants a violation in a temporary repository and one that shows a clean file passing; for containers, cover the three states of A5.

**Evidence.**

- `uv run just test tests/test_containers.py tests/test_docstrings.py tests/test_spelling.py tests/test_dependencies.py tests/test_tests.py -q` ends in `passed` with no failure.
- In a scratch copy of `iso:` with its parity table, each of these ends in `0 problem(s)`: `conv check containers`; `conv check docstrings $(git ls-files '*.py' | grep -E '^(src|tests|scripts)/')`; `conv check spelling $(git ls-files | grep -E '\.(py|md|toml|ya?ml)$')`. The planning session ran the source versions the same way and read `0 problem(s)` three times.
- In a scratch copy of `iso-ts:` with the same table, `conv check tests` ends in `0 problem(s)`. `conv test-index | wc -l` prints `313`.
- `conv check dependencies` is not compared on a source: it reads installed distributions, and the sources are not synced (section 4). Its evidence is its tests.
- `grep -rnE "deep_isochron|universalforcereconstruction|neighborwatch|isochron2pbvp|dissertation" src/conventions` prints only R1 source lines.

**Decisions.** R1 to R4, A5, A7. The code checks come from UniversalForceReconstruction because `deep_isochron` still runs its October versions of containers and spelling, which have no clean scope.

### Unit 3: document checks

**Goal.** Port the checks that read Markdown documents and the bibliography, with the document types as data that a repository can extend.

**Model.** `opus`.

**May change.** `src/conventions/checks/{md_math,docs,references}.py`, `src/conventions/bibliography.py`, `src/conventions/cli.py` (registrations only), `tests/test_md_math.py`, `tests/test_docs.py`, `tests/test_references.py`.

**Items.**

1. `checks/md_math.py` from `iso:scripts/checks/check_md_math.py`. `DOCS` and `PLANS` (`:53-54`) derive from `config.root`.
2. `checks/docs.py` from `iso-ts:scripts/checks/check_docs.py`. `ROOT`, `DOCS`, `CONVENTIONS` and `PACKAGE` (`:64-67`) derive from `config`. `STATUSES` and `REQUIRED_HEADINGS` stay in the module as the built-in types (A6). One function merges `config.doc_types` over them, and every rule reads the merged tables. Rule 8 covers the merged tables too.
3. `bibliography.py` from `iso:scripts/docs/generate_references.py`. `SOURCE` and `PAGE` (`:48-49`) derive from `config.root`. The page header (`_HEADER`, `:52`) names the generator as `conv references`.
4. `checks/references.py` from `iso:scripts/checks/check_references.py`. `SCOPE` (`:71`) is built from `config.package`. `load_generator` (`:102`) goes: the check imports `conventions.bibliography`.
5. Register `md-math`, `docs` and `references` with `conv check`, and `references` as a command.
6. Tests. Port `test_references_list_an_entry_with_a_key_field_under_that_key` and `test_references_reject_an_entry_with_neither_key_nor_author` (`iso:tests/test_checks.py:98` and `:118`). Add one planted-violation test for each of the eight rules listed in the module docstring of `iso:scripts/checks/check_docs.py:5-33`, one test that a `doc-types` entry adds a type, one that it replaces a built-in type's headings, and one test for each of the six rules of `check_md_math.py`.

**Evidence.**

- `uv run just test tests/test_md_math.py tests/test_docs.py tests/test_references.py -q` ends in `passed` with no failure.
- In a scratch copy of `iso:` with its parity table: `conv check docs` ends in `72 document(s) checked, 0 problem(s)`; `conv check md-math $(git ls-files '*.md')` ends in `72 file(s) checked, 0 problem(s)`; `conv check references $(git ls-files '*.py' '*.md' '*.bib')` ends in `all 89 cited keys resolve; no broken relative links`; after `conv references`, `git status --short docs/references.md` shows at most the header line of item 3 changed.
- In a scratch copy of `ufr:` with its parity table: `conv check docs` ends in `23 document(s) checked, 0 problem(s)`. The planning session ran the `iso-ts:` check on the `ufr:` documents with the two extra types and read that line.

**Decisions.** R1 to R4, A6, A9. The documents check comes from `iso-ts:` because it differs from `iso:` only by the `review` type.

### Unit 4: process checks

**Goal.** Port the rounds check of change documents and the handoff check.

**Model.** `opus`. The rounds check reads git history, and its base branch becomes configurable.

**May change.** `src/conventions/checks/{changes,handoff}.py`, `src/conventions/cli.py` (registrations only), `tests/test_changes.py`, `tests/test_handoff.py`, `tests/helpers.py`.

**Items.**

1. `checks/changes.py` from `iso:scripts/checks/check_changes.py`. `BASE_REF` (`:86`) is `origin/<config.base>`, at its three uses in `base_ref` (`:190-192`) and `main` (`:534-540`). The tuple `OLD_FORMAT` (`:96`) and its filter (`:543`) are not ported (A8). The docstring loses its sentence about them (`:61`).
2. `checks/handoff.py` from `iso:scripts/checks/check_handoff.py`. `ROOT` (`:54`) is `config.root` and `PACKAGE` (`:55`) is `src/<config.package>`.
3. Register `changes` and `handoff`.
4. Tests. Port `test_review_commits_are_those_claude_did_not_write` (`iso:tests/test_check_changes.py:40`) and the four handoff tests of `iso:tests/test_checks.py:35-82`. Add tests of the rounds check on a temporary git repository with an `origin` remote: a changed file without a row fails; a row that covers no changed file fails; a document with `base: <branch>` starts round 1 from that branch; `config.base` replaces `master`; a merged document is skipped.

**Evidence.**

- `uv run just test tests/test_changes.py tests/test_handoff.py -q` ends in `passed` with no failure.
- In a scratch copy of `iso-ts:` with its parity table, on the branch `test-scope` with `origin/master` fetched: `conv check changes` ends in `0 problem(s)`. The planning session ran the source check there, with `OLD_FORMAT` emptied, and read that line.
- In a scratch copy of `iso:` on `master`: `conv check changes` prints `` `HEAD` is on `origin/master`: no branch under review ``.

**Decisions.** A8. The rounds check comes from `deep_isochron` because it alone has the `base` frontmatter field and the `Co-Authored-By` rule together.

### Unit 5: Claude configuration and the `docs/` tree

**Goal.** Give a session in this repository its protocol, its agents and its guards, write the documents that the checks expect, and turn every check on for this repository.

**Model.** `opus`.

**May change.** `CLAUDE.md`, `.claude/**`, `docs/**`, `prek.toml`, `justfile`, `README.md`. **Must not change:** `src/`, `tests/`.

**Items.**

1. `.claude/rules/working-rules.md`: the text of section 5, verbatim.
2. `.claude/rules/python.md`: `sbx:.claude/rules/python.md`, which holds the jit rule of 2026-12-03, followed by the section *Tests* of `iso-ts:.claude/rules/python.md`. Remove the two sentences that mention Joon's global `CLAUDE.md` and the phrase "the root project's". Name no repository.
3. `.claude/agents/implementer.md`: `ufr:.claude/agents/implementer.md`, with two additions from `iso:.claude/agents/implementer.md`: the check runs after `git add` of every new file (`:55-56`), and the commit is authored as `Claude <noreply@anthropic.com>` with `--author` (`:58-60`). Its list of paths that the implementer never edits names `docs/roadmap.md`, `docs/architecture.md` and the design documents, and no archive.
4. `.claude/agents/test-reviewer.md` from `iso-ts:`, unchanged.
5. `.claude/hooks/block_history_rewrite.py` and `block_push.py` from `iso:`, under R1, and `.claude/settings.json` from `iso:`. The three source repositories hold the same code in these hooks; only docstrings differ.
6. `CLAUDE.md`, under 100 lines, modeled on `iso:CLAUDE.md`: the start-of-session reads, the duties during and at the end of a session, and the repository facts. The facts are those of section 4, the commit-author rule of `iso:CLAUDE.md`, and the sentence that this repository holds the master copy of the rules that other repositories will receive.
7. `docs/document-conventions.md`: the text of `iso-ts:docs/document-conventions.md` with no repository's name in it, without the sentence about the 26 old documents, with the checks named as `conv check <name>`, and with the start of round 1 written as the merge base with `origin/<base>`, where `base` is the key of `[tool.conventions]`.
8. `docs/coding-standards.md`: rules R1 to R7 of section 5, the tiers (one tier: `just test`), the table of `[tool.conventions]` keys, and the table of checks with what each enforces. It states assumptions A6 and A9 where they apply, each with an `[unconfirmed]` marker.
9. `docs/architecture.md`: the module map of `src/conventions/` as a fenced tree, and the path of one `conv check` call from `cli.main` through `config.load` to a check's `main`.
10. `docs/roadmap.md`: the text of section 11.
11. `docs/glossary.md`, with a row for each of: adopter, check, hook, clean scope, parity table, round, review commit. `docs/findings.md`, with A7 as its first row: the copies disagreed on whether plans are spell-checked. `docs/references.bib`, empty, and the generated `docs/references.md`.
12. `docs/index.md`, listing every document.
13. `docs/changes/2026-12-10-bootstrap.md`, status `in-progress`, with round 1 of *Review notes* covering units 1 to 5. Its `sources` names the plan.
14. `prek.toml`: one local hook per check, each with `entry = "uv run conv check <name>"` and the `files`, `types` and `pass_filenames` settings of the matching hook in `iso:prek.toml:36-47`; the hook `check-tests` as `iso-ts:prek.toml` has it. `justfile`: the recipes `references` and `test-index`.

**Evidence.**

- `uv run just check` exits 0, and the hook `check-docs` reports its documents with `0 problem(s)`.
- `uv run conv check changes` ends in `0 problem(s)` on the branch.
- `uv run just pending` prints two markers and nothing else, those of item 8.
- With one required heading removed from a scratch copy of `docs/changes/2026-12-10-bootstrap.md`, `uv run conv check docs` exits 1 and names that heading.

**Decisions.** The working rules are one file, the same in every repository (section 10). `.claude/rules/repo.md` is named in that file and does not exist until round 2; unit 6 records this in *Open issues*.

## 7. Baseline

The repository is empty, so nothing is red in it. The planning session ran the source tests and checks on 2026-12-10 with Python 3.13 and `pytest`, `pyyaml`, `markdown-it-py` and `bibtexparser` installed, without each source's own environment.

| Source | Command | Tail |
|---|---|---|
| `iso:` | `pytest tests/test_checks.py tests/test_check_changes.py --noconftest` | `9 passed` |
| `iso-ts:` | the same two files | `17 passed` |
| `ufr:` | `pytest tests/test_checks.py --noconftest` | `10 passed` |
| `ufr-ff:` | the same file | `16 passed` |
| `sbx:` | `pytest tests/test_check_changes.py --noconftest` | `1 passed` |
| `iso:` | `check_docs.py` | `72 document(s) checked, 0 problem(s)` |
| `iso:` | `check_md_math.py` | `72 file(s) checked, 0 problem(s)` |
| `iso:` | `check_references.py` | `all 89 cited keys resolve; no broken relative links` |
| `iso:` | `check_containers.py`, `check_docstrings.py`, `check_spelling.py` | `0 problem(s)` each |
| `iso-ts:` | `check_tests.py`; `list_tests.py \| wc -l` | `0 problem(s)`; `313` |
| `iso-ts:` | `check_changes.py` on `test-scope` | `0 problem(s)` |
| `ufr:` | `check_docs.py` | `23 document(s) checked, 0 problem(s)` |

`check_dependencies.py` printed 501 problems at `iso:` in that environment, all of the form "not installed", because the source was not synced. That count is not a baseline. `check_handoff.py` needs `just` on the path, which the planning environment lacked.

## 8. The documents unit

Unit 6 is the orchestrator's. It runs `uv run just check` and `uv run just test` once in full before writing.

- **Change document** `docs/changes/2026-12-10-bootstrap.md`, status `landed`: *Summary*; *Design* (assumptions A1 to A12 with their standing, those of A2, A3 and A10 each with an `[unconfirmed]` marker, and each adaptation of a ported check by file); *Bugs fixed*; *Tests* with exact counts and the parity tails of section 6; *Open issues* (the missing `repo.md`; the `.claude/` files here are GPL until round 2 gives synced files their MIT license; `conv check dependencies` has no comparison on a source); *Review notes*.
- **ADR-0001, delivery,** and **ADR-0002, the license split,** status `accepted`, from section 10.
- **`docs/roadmap.md`:** units 1 to 5 appended to the *Done* ledger.
- **`docs/index.md`** lists every document, the two ADRs under *In force*.
- **The plan's** status becomes `executed`.

## 9. Gates

- **Stop after unit 3.** Push `bootstrap`, report the parity tails of units 2 and 3, and wait for Joon.
- **Stop after unit 6.** Push, report the output of `just pending`, and wait. Joon reviews and merges.
- **A parity tail that differs** from section 6 stops the run. Report the first differing line and do not adjust the check to match.
- **A missing `Config` field** found in units 2 to 4 stops the run, since section 5 is Joon's to change.
- **A subagent's stop.** The orchestrator decides only if this document settles the question. Otherwise it stops and asks.
- **Never:** change a file in a source clone other than a scratch copy; create a tag; amend or rebase a pushed commit.

## 10. Decisions and where they are recorded

Joon made every decision below on 2026-12-10 unless section 2 says otherwise. A decision that a later round implements is recorded in the roadmap now and in an ADR when its round lands.

| Decision | Reason | Recorded in | ADR test |
|---|---|---|---|
| One public repository holds a package with the checks; shared Claude files are synced into each adopter and committed there | A cloud session loads neither locally installed plugins nor marketplaces that a repository declares, and a plugin cannot carry `CLAUDE.md` or `.claude/rules/`; a private dependency would break `uv sync`, CI and cloud sessions of the public adopters | ADR-0001 | Meets it: new ADR |
| The skills stay private, in their own source repository, and load from Joon's account | Nothing fetches a skill at install time, so a private skills repository breaks nothing | ADR-0001 | With the row above |
| GPL-3.0-or-later for the package, MIT for the files it syncs into adopters | Derived tools stay open; synced files can sit in a repository under any license | ADR-0002 | Meets it: new ADR |
| Repo-specific rules are data in `[tool.conventions]`; a check that needs code stays in its repository as a local hook; no plugin interface | A plugin interface would be an API to keep stable across four pinned versions, for one user today | Change document *Design*; `docs/coding-standards.md` | No |
| The repository follows its own conventions and is the first adopter | A rule change affects four repositories, so it gets at least the review of a code change | `CLAUDE.md` | No |
| The `test-scope` rules are part of the first version | Joon wants the test rule in every repository | Change document *Design* | No |
| Names: repository `research-conventions`, package `conventions`, command `conv` | Joon's choice over `rulebook`, `trellis`, `groundrules` and `charter` | `README.md` | No |
| The working rules are one file, identical in every adopter; the global `CLAUDE.md` is retired; the "untested items" clause is dropped and the rule on a check's outcome is added | The global file and the copies had drifted; no repository keeps a list of untested items | `.claude/rules/working-rules.md` | No |
| Synced files are identical everywhere; a repository's own text and new rules go in a local addendum and move upstream at retro | A rule then has one reading; a branch is not stopped for a release | Roadmap, round 2; ADR-0003 then | Meets it: later ADR |
| Generated regions between markers, kept fresh by a hook that rewrites them; no template engine; the hook also adds empty *Review notes* rows, and the check fails on an empty *Change* cell | A generated block inside a hand-written file is what `architecture.md` needs; prose stays plain Markdown | Roadmap, round 3; ADR-0004 then | Meets it: later ADR |
| Every document gains a `summary` field and `index.md` is generated; the module tree takes its notes from module docstrings | Type and status are already in the frontmatter; a note beside the code cannot go stale separately | Roadmap, round 3 | No |
| A `form` number per document type; the package holds only the current form's rules; an older form requires a terminal status; lossless migrations run everywhere and structural ones only on in-progress documents; old migration steps are pruned | Restructuring 874 reviewed rows would rewrite Joon's verdicts; keeping every old rule would make the package a history of itself | Roadmap, round 4; ADR-0005 then | Meets it: later ADR |
| The ledgers stay hand-edited Markdown; the glossary converts first, later | Prose with math is clumsy in a data file, and the checks read Markdown | Roadmap, after round 4 | No |
| A version bump is its own branch in each adopter | A rule change stays out of the review table of unrelated work | Roadmap, round 2 | No |
| Order of adoption: `sandbox` as pilot, then UniversalForceReconstruction and `deep_isochron`, then `CONTEXT_FLUX_NO` after its `refactor-foundation` merges | `sandbox` is the smallest and has no old-format documents | Roadmap | No |
| `literature-wiki` is out of scope | It has no branches, reviews or tests; Joon develops its rules separately | Section 2 | No |

## 11. Roadmap text

Unit 5 writes this text as the body of `docs/roadmap.md`, under the frontmatter and the heading that the document check requires.

**Round 1, `bootstrap`.** The package `conventions` with the ported checks, the table `[tool.conventions]`, the command `conv`, the tests of every check, and this repository's own documents and Claude configuration.

**Round 2, `sync`.** `conv sync` writes the shared `.claude/` files and `docs/document-conventions.md` into an adopter, and `conv sync --check` fails on a hand edit. Synced files carry the MIT license. `.claude/rules/repo.md` is the adopter's addendum. The document forms move from Python tables to one data file, and `conv new <type>` writes the scaffold of a document from it. ADR-0003 records the identical-files rule.

**Round 3, `regions`.** Generated regions between markers; generators for `index.md` from frontmatter, for the module tree from module docstrings, and for the tables of `document-conventions.md`; the `summary` field; a hook that rewrites stale regions and adds empty *Review notes* rows. Rule 8 of the document check is removed. ADR-0004.

**Round 4, `forms`.** The `form` field per document type, `conv migrate`, and the rule that an older form needs a terminal status. ADR-0005.

**Adoption.** `sandbox` adopts first, in a branch of its own that deletes `scripts/checks/`, pins the package and syncs the shared files. UniversalForceReconstruction and `deep_isochron` follow, then `CONTEXT_FLUX_NO` after `refactor-foundation` merges. Joon then replaces his global `CLAUDE.md` and deletes `~/.claude/rules/python.md`.

**Later.** The glossary as a data file. A wiki profile, if `literature-wiki`'s own rules turn out to share enough.

**Done.** The ledger is empty until unit 6.
