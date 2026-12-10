---
type: decision
id: ADR-0002
status: accepted
updated: 2026-12-11
sources:
  - "../plans/2026-12-10-bootstrap.md"
---

# ADR-0002: The package is under the GPL, and the files it syncs are under MIT

## Context

### Motivation

- The package is public ([ADR-0001](0001-delivery.md)), so it needs a license before its
  first tag.
- The files that the package will sync into an adopter are committed in that adopter,
  which has a license of its own.

### Forces

Joon wants a tool derived from the checks to stay open. A synced file has to be able to
sit in a repository under any license, since the adopters do not share one.

## Decision

The package `conventions` is licensed under GPL-3.0-or-later; the text is in `LICENSE`.
The files that the package syncs into an adopter are licensed under MIT. Round 2 of
[`../roadmap.md`](../roadmap.md) builds the sync and marks those files.

## Consequences

- A tool built from the checks is released under the GPL too.
- Until round 2, the `.claude/` files of this repository carry no MIT notice and fall
  under the GPL like the rest of the tree.
- Joon confirms with his employer that he may publish the code before the first tag.

## Alternatives rejected

- **MIT for everything.** A derived tool could then be closed.
- **The GPL for everything.** A synced file would bring the GPL into an adopter under
  another license.

## History

- 2026-12-11 (`bootstrap`): accepted.
