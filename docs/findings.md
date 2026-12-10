---
type: findings
status: current
updated: 2026-12-10
sources:
  - "The plan of round 1, plans/2026-12-10-bootstrap.md, assumption A7"
---

# Findings

The append-only ledger of anything discovered that bears on a result of the checks or
constrains a later branch. A row is never edited except for its *State*.

| # | Date | Finding | Evidence | Affects | Action | State |
|---|---|---|---|---|---|---|
| 1 | 2026-12-10 | The copies of the spelling check disagreed on whether plans are spell-checked: the copies in `sandbox` and UniversalForceReconstruction skip `docs/plans`, because they were ported before Joon decided on 2026-11-25, for `deep_isochron`, that plans stay in scope (A7). | The plan of round 1, assumption A7; the `deep_isochron` spelling check printed `0 problem(s)` on the plans of `deep_isochron` and of `sandbox` | `conv check spelling` and `codespell` in every adopter | The package skips no `plans` directory, and `[tool.codespell]` here does not skip `docs/plans`; Joon extended the decision to every adopter on 2026-12-10 | closed |
