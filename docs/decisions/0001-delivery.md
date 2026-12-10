---
type: decision
id: ADR-0001
status: accepted
updated: 2026-12-11
sources:
  - "../plans/2026-12-10-bootstrap.md"
---

# ADR-0001: The checks ship as a public package, and shared files are synced

## Context

### Motivation

- Four repositories carried the same check scripts as separate copies, and the copies
  had drifted. The spelling check of two of them still skipped `docs/plans`, after the
  third had stopped ([`../findings.md`](../findings.md), finding 1).
- A cloud session of Claude loads neither a locally installed plugin nor a marketplace
  that a repository declares, and a plugin cannot carry `CLAUDE.md` or `.claude/rules/`.
  Evidence: *[not recorded]*; Joon stated it in the planning chat of 2026-12-10.
- Some adopters are public. A private dependency would break `uv sync`, CI and a cloud
  session in each of them.

### Forces

A rule has to reach every adopter in one form, and a session in an adopter has to find
it without a network step of its own. The Claude files are read from the repository's
tree, so they have to be committed there. The checks are code, so they can be installed.
The skills are loaded from Joon's account and are fetched by nothing at install time.

## Decision

One public repository, `research-conventions`, holds the package `conventions` with the
checks and the command `conv`. An adopter pins the package by a git tag and states its
own facts in the table `[tool.conventions]` of its `pyproject.toml`
([`../coding-standards.md`](../coding-standards.md) § Configuration). The package is not
published to PyPI.

The shared Claude files and `docs/document-conventions.md` are synced into each adopter
and committed there. Round 2 of [`../roadmap.md`](../roadmap.md) builds the command that
syncs them.

The skills stay private, in a source repository of their own, and load from Joon's
account.

## Consequences

- A rule changes in one place, and an adopter receives it by moving its pin.
- A version bump is a branch of its own in each adopter.
- This repository follows its own conventions and is their first adopter.
- Until round 2, an adopter that pins the package copies the shared files by hand.

## Alternatives rejected

- **A Claude plugin.** It does not load in a cloud session and cannot carry the files
  under `.claude/rules/`.
- **A private repository for the package.** It breaks `uv sync`, CI and cloud sessions
  of the public adopters.
- **The copies as they were.** Each sync between copies was done by hand. The decision
  of 2026-11-25 to spell-check plans had not reached two of the copies by 2026-12-10.

## History

- 2026-12-11 (`bootstrap`): accepted.
