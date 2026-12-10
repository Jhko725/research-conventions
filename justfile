# The project's commands, one recipe each; `uv run just --list` prints them. CI calls
# these recipes too, so each command list is written once.

set shell := ["bash", "-euo", "pipefail", "-c"]

# Show the recipes
default:
    @just --list

# Sync the environment, then install the git hooks
setup:
    uv sync
    uv run prek install

# `check` ends with a grep because ty honors ignore comments, so a clean run does not
# prove there are none. CI passes ty="uvx ty@latest" to check against the newest ty;
# locally the pinned dev-group copy runs.

# Lint, format and spelling checks, then the type check of src
check ty="uv run ty":
    uv run prek run --all-files
    {{ty}} check src
    ! grep -rn 'ty: ignore' src

# The tests, with pytest's arguments: `just test`, `just test tests/test_cli.py -q`
test *arguments:
    uv run pytest {{arguments}}

# Write docs/references.md from docs/references.bib
references:
    uv run conv references

# The test index that the test-reviewer agent reads: one line per test of the suite
test-index:
    uv run conv test-index

# Every [unconfirmed] marker under docs/ with its file and line. The conventions
# document is left out: it defines the marker rather than using it.
pending:
    #!/usr/bin/env bash
    set -euo pipefail
    [ -d docs ] || exit 0
    grep -rnF --include='*.md' --exclude=document-conventions.md --exclude-dir=plans '[unconfirmed]' docs || true
