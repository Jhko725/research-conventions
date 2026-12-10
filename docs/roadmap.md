---
type: roadmap
status: current
updated: 2026-12-11
sources:
  - "The plan of round 1, plans/2026-12-10-bootstrap.md, section 11"
---

# Roadmap

**Round 1, `bootstrap`.** The package `conventions` with the ported checks, the table `[tool.conventions]`, the command `conv`, the tests of every check, and this repository's own documents and Claude configuration.

**Round 2, `sync`.** `conv sync` writes the shared `.claude/` files and `docs/document-conventions.md` into an adopter, and `conv sync --check` fails on a hand edit. Synced files carry the MIT license. `.claude/rules/repo.md` is the adopter's addendum. The document forms move from Python tables to one data file, and `conv new <type>` writes the scaffold of a document from it. ADR-0003 records the identical-files rule.

**Round 3, `regions`.** Generated regions between markers; generators for `index.md` from frontmatter, for the module tree from module docstrings, and for the tables of `document-conventions.md`; the `summary` field; a hook that rewrites stale regions and adds empty *Review notes* rows. Rule 8 of the document check is removed. ADR-0004.

**Round 4, `forms`.** The `form` field per document type, `conv migrate`, and the rule that an older form needs a terminal status. ADR-0005.

**Adoption.** `sandbox` adopts first, in a branch of its own that deletes `scripts/checks/`, pins the package and syncs the shared files. UniversalForceReconstruction and `deep_isochron` follow, then `CONTEXT_FLUX_NO` after `refactor-foundation` merges. Joon then replaces his global `CLAUDE.md` and deletes `~/.claude/rules/python.md`.

**Later.** The glossary as a data file. A wiki profile, if `literature-wiki`'s own rules turn out to share enough.

## Done

| When | Branch | What | Record |
|---|---|---|---|
| 2026-12-11 | `bootstrap` | Unit 1: the package skeleton, `Config` read from `[tool.conventions]`, the command `conv`, the task runner and CI | [`changes/2026-12-10-bootstrap.md`](changes/2026-12-10-bootstrap.md) |
| 2026-12-11 | `bootstrap` | Unit 2: the code checks `containers`, `docstrings`, `spelling`, `dependencies` and `tests`, and the test index | the same document |
| 2026-12-11 | `bootstrap` | Unit 3: the document checks `md-math`, `docs` and `references`, and the bibliography generator | the same document |
| 2026-12-11 | `bootstrap` | Unit 4: the process checks `changes` and `handoff` | the same document |
| 2026-12-11 | `bootstrap` | Unit 5: the Claude configuration, the `docs/` tree, and every check run on this repository | the same document; [ADR-0001](decisions/0001-delivery.md), [ADR-0002](decisions/0002-license-split.md) |
