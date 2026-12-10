# From Jhko725/UniversalForceReconstruction scripts/checks/check_dependencies.py at 63a97e8.  # noqa: E501
"""Check three kinds of import rule that no linter carries.

1. Every top-level package imported under ``src``, ``tests`` or ``scripts`` is declared
   in ``pyproject.toml``: in ``dependencies``, an optional extra, or a dependency
   group. An import name is mapped to its distribution through the installed
   environment (``yaml`` to ``PyYAML``), so a package that arrives only through another
   one's dependencies fails here. The standard library, the package itself, and the
   modules that ``tests`` and ``scripts/checks`` import from their own directories are
   not packages to declare.
2. No module under ``src`` imports from ``scripts``, ``notebooks`` or ``tests``.
3. No module under a directory of an import rule (`Config.import_rules`) imports the
   rule's subpackage of the package or one of its libraries.

Only absolute imports name a top-level package; a relative import is checked by the
import rules when it reaches the rule's subpackage (``from .. import units``,
``from ..units import Scales``).

Usage: ``conv check dependencies`` (no arguments). Exits 1 when anything is flagged.
"""

from __future__ import annotations

import argparse
import ast
import re
import sys
import tomllib
from collections.abc import Iterator, Mapping
from importlib.metadata import packages_distributions
from pathlib import Path

from conventions.config import Config, ImportRule


SCANNED = ("src", "tests", "scripts")
NOT_FROM_PACKAGE = frozenset({"scripts", "notebooks", "tests"})
_REQUIREMENT_NAME = re.compile(r"^\s*([A-Za-z0-9][A-Za-z0-9._-]*)")


def normalize(name: str) -> str:
    """The PEP 503 form of a distribution name: lowercase, runs of ``-_.`` as ``-``."""
    return re.sub(r"[-_.]+", "-", name).lower()


def declared(pyproject: dict) -> set[str]:
    """The normalized names of every distribution `pyproject` declares."""
    project = pyproject.get("project", {})
    requirements = list(project.get("dependencies", []))
    for extra in project.get("optional-dependencies", {}).values():
        requirements += extra
    for group in pyproject.get("dependency-groups", {}).values():
        requirements += [r for r in group if isinstance(r, str)]  # not include-group
    names = set()
    for requirement in requirements:
        match = _REQUIREMENT_NAME.match(requirement)
        if match:
            names.add(normalize(match.group(1)))
    return names


def local_modules(root: Path) -> set[str]:
    """The module names that ``tests`` and ``scripts/checks`` under `root` import from
    their own directories, such as ``helpers``."""
    names = set()
    for directory in (root / "tests", root / "scripts" / "checks"):
        if directory.exists():
            names |= {path.stem for path in directory.glob("*.py")}
    return names


def imports(path: Path) -> list[tuple[int, str, int]]:
    """``(line, dotted name, level)`` for every import of `path`; a ``from`` import
    also lists ``module.name`` for each imported name."""
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    found = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                found.append((node.lineno, alias.name, 0))
        elif isinstance(node, ast.ImportFrom):
            module = node.module or ""
            found.append((node.lineno, module, node.level))
            for alias in node.names:
                name = f"{module}.{alias.name}".lstrip(".")
                found.append((node.lineno, name, node.level))
    return found


def python_files(root: Path) -> list[Path]:
    """Every ``.py`` file under `SCANNED` in `root`."""
    return [
        path
        for directory in SCANNED
        if (root / directory).exists()
        for path in sorted((root / directory).rglob("*.py"))
    ]


def forbids(
    config: Config, rule: ImportRule, path: Path, name: str, level: int
) -> bool:
    """Whether the import of `name` at relative `level` from `path`, a module of the
    rule's directory, is a forbidden library or reaches the forbidden subpackage."""
    if level == 0 and name.split(".")[0] in rule.libraries:
        return True
    if level == 0:
        absolute = name.split(".")
    else:
        anchor = path.relative_to(config.root / "src").with_suffix("").parts[:-level]
        absolute = [*anchor, *name.split(".")] if name else list(anchor)
    return absolute[:2] == [config.package, rule.subpackage]


def directory_problems(
    config: Config, path: Path, shown: str, imported: list[tuple[int, str, int]]
) -> Iterator[str]:
    """The flagged imports of `path` under `Config.import_rules`, one report per rule
    and import statement."""
    for rule in config.import_rules:
        if not path.is_relative_to(
            config.root / "src" / config.package / rule.directory
        ):
            continue
        flagged = {}
        for line, name, level in imported:
            if line not in flagged and forbids(config, rule, path, name, level):
                flagged[line] = rule.reason.format(name=name)
        for line, reason in flagged.items():
            yield f"{shown}:{line}: {reason}"


def undeclared(
    top: str, known: set[str], distributions: Mapping[str, list[str]]
) -> str | None:
    """The distributions that provide the top-level module `top`, as text for a
    report, when none of them is in `known`; `None` when one is declared."""
    candidates = {normalize(d) for d in distributions.get(top, [])}
    if candidates & known:
        return None
    return ", ".join(sorted(candidates)) or "not installed"


def problems(config: Config, pyproject: dict) -> Iterator[str]:
    """Every flagged import, as ``file:line: reason``."""
    known = declared(pyproject)
    distributions = packages_distributions()
    # The top-level modules that need no declaration.
    exempt = {
        *sys.stdlib_module_names,
        config.package,
        *local_modules(config.root),
        *NOT_FROM_PACKAGE,
    }
    for path in python_files(config.root):
        shown = path.relative_to(config.root).as_posix()
        imported = imports(path)
        yield from directory_problems(config, path, shown, imported)
        for line, name, level in imported:
            top = name.split(".")[0]
            if level or not top:
                continue
            if shown.startswith("src/") and top in NOT_FROM_PACKAGE:
                yield f"{shown}:{line}: the package imports from `{top}`"
            found = None if top in exempt else undeclared(top, known, distributions)
            if found is not None:
                yield (
                    f"{shown}:{line}: `{top}` ({found}) is not declared in"
                    " pyproject.toml"
                )


def main(config: Config, argv: list[str]) -> int:
    """Run the rules over the repository; return the exit code.

    The check takes no arguments; `argv` is parsed only to reject any.
    """
    argparse.ArgumentParser(
        prog="conv check dependencies", description=__doc__
    ).parse_args(argv)
    pyproject = tomllib.loads(
        (config.root / "pyproject.toml").read_text(encoding="utf-8")
    )
    found = sorted(set(problems(config, pyproject)))
    for problem in found:
        print(problem)
    print(f"{len(found)} problem(s)")
    return 1 if found else 0
