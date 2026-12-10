---
type: glossary
status: current
updated: 2026-12-10
sources:
  - "The plan of round 1, plans/2026-12-10-bootstrap.md, unit 5, item 11"
---

# Glossary

Every term of this repository, named once. The columns are those of
[`document-conventions.md`](document-conventions.md) § Glossary and notation; a cell
that does not apply holds a dash.

| Term | Symbol | Code name | Unit or range | Definition | Avoid |
|---|---|---|---|---|---|
| adopter | — | — | — | A repository that pins the package and runs its checks, configured by its own `[tool.conventions]` table. | client, consumer, user repository |
| check | — | `CHECKS`, `conv check <name>` | exit code 0, 1 or 2 | A module under `checks/` whose `main` reads the text or syntax of a repository and reports what breaks a rule. | linter, validator, script |
| hook | — | the entries of `prek.toml` | — | A command that `prek` runs on a commit and in `just check`; each check of the package runs as a local hook. | pre-commit check |
| clean scope | — | `Config.clean` | a list of paths | The paths where the strict code rules of the containers and docstrings checks apply. | strict paths |
| parity table | — | — | — | The `[tool.conventions]` table appended to a scratch copy of a source repository, so that a ported check can be compared with the source check there. | test configuration |
| round | — | `### Round <n>: from <commit>` | n ≥ 1 | A review round of a change document's *Review notes*, or one of the four branches that build this package. The context says which; a review round is a "review round" where both appear. | iteration, phase |
| review commit | — | `review_commits` | — | A commit to a change document that Claude did not author and that changes a *Thoughts* or *Modifications* cell; it closes one review round and starts the next. | review |
