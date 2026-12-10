---
type: index
status: current
updated: 2026-12-11
sources:
  - "Every document under docs/"
---

# Index

Every document under `docs/`, with its status. The kinds of document and their forms
are in [`document-conventions.md`](document-conventions.md).

## Reference

| Document | Status | Holds |
|---|---|---|
| [`architecture.md`](architecture.md) | current | the module map and the path of one `conv check` call |
| [`roadmap.md`](roadmap.md) | current | the rounds of the package, the order of adoption, and the Done ledger |
| [`coding-standards.md`](coding-standards.md) | current | the rules of the package, the keys of `[tool.conventions]`, and the checks |
| [`document-conventions.md`](document-conventions.md) | current | the kinds of document, their forms, and the checks that enforce them |
| [`glossary.md`](glossary.md) | current | every term, named once |
| [`findings.md`](findings.md) | current | the append-only ledger of findings |
| [`references.md`](references.md) | current | the bibliography, generated from `references.bib` |

## Decisions

### In force

| ADR | Status | Decision |
|---|---|---|
| [0001](decisions/0001-delivery.md) | accepted | the checks ship as a public package; shared files are synced into each adopter |
| [0002](decisions/0002-license-split.md) | accepted | GPL-3.0-or-later for the package, MIT for the files it syncs |

### Superseded

| ADR | Status | Successor |
|---|---|---|

## Changes

| Document | Status | Branch |
|---|---|---|
| [`changes/2026-12-10-bootstrap.md`](changes/2026-12-10-bootstrap.md) | landed | `bootstrap` |

## Plans

| Document | Status | Round |
|---|---|---|
| [`plans/2026-12-10-bootstrap.md`](plans/2026-12-10-bootstrap.md) | executed | round 1, `bootstrap` |
