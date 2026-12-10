# Working conventions for Claude in this repository

This repository holds the package `conventions`, the checks of code and documents that
Joon's research repositories share, run as the command `conv`. It is the master copy of
the rules that the other repositories will receive: `sandbox`,
UniversalForceReconstruction, `deep_isochron` and `CONTEXT_FLUX_NO`, in that order of
adoption ([`docs/roadmap.md`](docs/roadmap.md)). The repository follows its own
conventions and is their first adopter, so a change to a rule gets at least the review
of a change to code.

Joon's working rules are in `.claude/rules/`: `working-rules.md` for every session, and
`python.md` when a Python file is read. The conventions they rest on are in the
`code-conventions` skill. Where a skill and this repository's files disagree, this
repository's files take precedence: the skill serves several repositories and can
describe a format that this one has replaced. This file carries the session protocol
and the facts Claude cannot infer from the code. Where each convention is enforced here
is [`docs/coding-standards.md`](docs/coding-standards.md) for code and
[`docs/document-conventions.md`](docs/document-conventions.md) for documents; both name
the checks that stand in for prose.

## Start of a session

In a fresh clone, run `uv run just setup` first: it syncs the environment and installs
the git hooks, without which a commit runs no check.

This reading list is for a session that plans, reviews or orchestrates. A subagent that
implements one commit from a brief reads what its brief names, and nothing else here.

1. Read `docs/index.md`, then `docs/architecture.md`, then `docs/roadmap.md`.
2. Find the branch's change document `docs/changes/<YYYY-MM-DD>-<branch>.md`. Its
   *Review notes* is the current state of the review: rows with *Thoughts* or
   *Modifications* filled in are instructions for this session, and those two columns
   are never edited except when asked.
3. Read `docs/findings.md` for anything that constrains the task, any ADR in
   `docs/decisions/` that covers the area being touched, and the glossary before naming
   anything.

## During and at the end of a session

- The change document follows `docs/document-conventions.md` § Change documents and is
  updated in the same commit as the code: every file the commit touches gets a row in
  the open round of *Review notes*, with its *Change* cell filled, in that commit. The
  open round is the last one. A round is closed once Joon has filled a *Thoughts* cell
  of it: its rows are never edited again, and the next change opens a new round under
  ``### Round <n>: from `<commit>` ``, naming his latest review commit. Claude fills
  *Modifications* only when asked. A test's outcome is stated only after that test has
  run on the code the document describes.
- `docs/roadmap.md` is the single current plan: finished items are appended to its
  *Done* ledger, never inserted or deleted, in the same commit as the work.
  `git log -p docs/roadmap.md` is the project diary.
- `docs/architecture.md` follows every module move, rename, addition or removal;
  `docs/index.md` lists every document under `docs/` with its status.
- A decision that Claude takes without Joon is marked `[unconfirmed]` where it is
  stated; `just pending` lists every marker.
- `just check` is clean, and the test files of the touched modules pass; the full suite
  runs once at the end (`docs/coding-standards.md` § Tiers and commands).

## Repository facts

- `Jhko725/research-conventions` is public, and its default branch is `main`
  (`[tool.conventions] base = "main"` in `pyproject.toml`). Adopters install the
  package from a git tag, not from PyPI.
- Python 3.13; `uv sync` (the `dev` group is uv's default). Every command is a recipe in
  the `justfile`, and CI runs the same recipes. The package imports no JAX, so the
  tests need no platform variable. A cloud session has two cores and 7 GB.
- `just check` runs `prek run --all-files`, which sees only tracked files: `git add` a
  new file before running it, or the check passes without having read the file. Every
  check of the package runs as a local hook of `prek.toml` on this repository too.
- A check reads text or syntax and never imports the repository it checks. A fact
  about one repository is a key of its `[tool.conventions]` table, never a constant of
  a check (`docs/coding-standards.md` § Rules).
- The session that changes a dependency runs `uv lock` and commits `uv.lock` with the
  change. It never passes `--upgrade`.
- A pushed commit is never amended or rebased, and a branch is never force-pushed: a
  change to a pushed commit is a new commit on top, because Joon may already have
  merged it. A hook in `.claude/settings.json`,
  `.claude/hooks/block_history_rewrite.py`, blocks every `git rebase` and force-push,
  and a `git commit --amend` unless it can tell that no remote branch holds `HEAD`.
- A commit by Claude is authored as `Claude <noreply@anthropic.com>` and ends with a
  `Co-Authored-By` trailer of the model that wrote it. In a local clone the git
  identity is Joon's, so the commit passes `--author`, and `just check` runs with
  `GIT_AUTHOR_NAME` and `GIT_AUTHOR_EMAIL` set the same way. `conv check changes` tells
  a review commit of Joon's from a commit of Claude's by the author and the trailer.
- A source repository that a check was ported from is read-only from here. A ported
  module opens with one comment line naming the repository, the path and the commit.
