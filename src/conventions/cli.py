"""Run a check or a command of the package as `conv`.

The grammar has two forms. ``conv check <name> [arguments]`` runs the check registered
under ``<name>``, and ``conv <command> [arguments]`` runs a registered command, such as
``conv references``. The arguments after the name go to the check or the command
unparsed, so that a hook can pass it a list of files.

A check registers by one entry in `CHECKS`, and a command by one entry in `COMMANDS`.
Each entry maps the name to a function with the signature

```python
def main(config: Config, argv: list[str]) -> int: ...
```

which receives the repository's `Config` and the arguments, and returns the exit code:
0 when nothing is flagged, 1 when something is. `main` loads the configuration once,
after it has found the function to run, and passes it on; no check reads it itself.

Exit code 2 means that the call itself was wrong. `conv check` with a name that is not
registered prints the registered names and exits 2. A name after `conv` that is not
``check`` or a registered command is rejected by the parser with its usage text, also
with exit code 2. A `ConfigError` prints its message and exits 2.
"""

import argparse
import sys
from collections.abc import Callable

from conventions import bibliography, config, test_index
from conventions.checks import (
    changes,
    containers,
    dependencies,
    docs,
    docstrings,
    handoff,
    md_math,
    references,
    spelling,
    tests,
)
from conventions.config import Config, ConfigError


Entry = Callable[[Config, list[str]], int]
"""The signature of a registered check or command."""

CHECKS: dict[str, Entry] = {
    "changes": changes.main,
    "containers": containers.main,
    "dependencies": dependencies.main,
    "docs": docs.main,
    "docstrings": docstrings.main,
    "handoff": handoff.main,
    "md-math": md_math.main,
    "references": references.main,
    "spelling": spelling.main,
    "tests": tests.main,
}
"""The checks that ``conv check <name>`` runs, by name."""

COMMANDS: dict[str, Entry] = {
    "references": bibliography.main,
    "test-index": test_index.main,
}
"""The commands that ``conv <name>`` runs, by name, beside ``check``."""


def _parser() -> argparse.ArgumentParser:
    """The parser of ``conv``, with one subcommand for ``check`` and one for each entry
    of `COMMANDS`."""
    parser = argparse.ArgumentParser(
        prog="conv",
        description="Run a check or a command of the package `conventions`.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    check = subparsers.add_parser("check", help="run the check registered as NAME")
    check.add_argument("name", help="the name of the check")
    check.add_argument("arguments", nargs=argparse.REMAINDER, help="for the check")
    for name in COMMANDS:
        command = subparsers.add_parser(name, help=f"run the command `{name}`")
        command.add_argument("arguments", nargs=argparse.REMAINDER, help="for it")
    return parser


def main(argv: list[str] | None = None) -> int:
    """Run the check or command that `argv` names, and return its exit code.

    `argv` defaults to the arguments of the process, without the program name.
    """
    arguments = _parser().parse_args(argv)
    if arguments.command == "check":
        entry = CHECKS.get(arguments.name)
        if entry is None:
            registered = ", ".join(sorted(CHECKS)) or "none"
            print(
                f"conv: no check named `{arguments.name}`; registered: {registered}",
                file=sys.stderr,
            )
            return 2
    else:
        entry = COMMANDS[arguments.command]
    try:
        loaded = config.load()
    except ConfigError as error:
        print(f"conv: {error}", file=sys.stderr)
        return 2
    return entry(loaded, arguments.arguments)
