# From Jhko725/UniversalForceReconstruction scripts/checks/check_containers.py at 37736a5.  # noqa: E501
"""Check the container rule of `docs/coding-standards.md`: which class holds which kind
of value.

A value that a JAX transform sees is an ``eqx.Module``; a value that must stay out of
tracing is a frozen ``@dataclass`` holding NumPy or Python values; a ``NamedTuple`` is
allowed only where the tuple structure is the interface. The rule cannot be read off a
type at runtime, so the check walks the syntax tree of every module in the clean paths
under ``src`` (`Config.clean`) and flags three patterns:

1. A class decorated ``@dataclass(frozen=True)``, in any spelling, whose field
   annotation mentions ``Array`` (``Float[Array, ...]``, a bare ``Array``,
   ``jax.Array``). A mutable dataclass is a Hydra schema or a stateful service, and a
   service holds what it needs.
2. A class deriving from ``NamedTuple`` that the repository's `NamedTupleRule` forbids:
   one under a path of ``banned-under``, or one whose name does not end in
   ``allowed-suffix`` when that is set. With neither set, no ``NamedTuple`` is
   flagged.
3. A field whose default is ``eqx.field(static=True)`` and whose annotation mentions
   ``Array``: a static field decides the traced program's structure, and an array
   there is a new program per value.

In tests 1 and 3, an ``Array`` inside a ``Callable[...]`` subscript is a function's
signature, not an array, and is not flagged.

Usage: ``conv check containers`` (no arguments: it walks the clean paths under ``src``
that exist). Exits 1 when anything is flagged.
"""

from __future__ import annotations

import argparse
import ast
from collections.abc import Iterator
from pathlib import Path

from conventions.config import Config


def in_scope(root: Path, path: Path, scope: tuple[str, ...]) -> bool:
    """Whether `path` (absolute, or relative to the working directory) lies inside
    `scope`, a tuple of paths relative to `root`."""
    try:
        relative = path.resolve().relative_to(root).as_posix()
    except ValueError:
        return False
    return any(relative == entry or relative.startswith(entry + "/") for entry in scope)


def source_roots(config: Config) -> list[Path]:
    """The clean paths under ``src`` that exist, ``src`` itself included, as absolute
    paths. A clean path that is listed before it exists is skipped."""
    return [
        config.root / entry
        for entry in config.clean
        if (entry == "src" or entry.startswith("src/"))
        and (config.root / entry).exists()
    ]


def mentions_array(annotation: ast.AST) -> bool:
    """Whether `annotation` names ``Array`` as a name or an attribute, also inside a
    string annotation, outside any ``Callable[...]`` subscript."""
    if (
        isinstance(annotation, ast.Subscript)
        and _name_of(annotation.value) == "Callable"
    ):
        return False
    if isinstance(annotation, ast.Name):
        return annotation.id == "Array"
    if isinstance(annotation, ast.Attribute):
        return annotation.attr == "Array"
    if isinstance(annotation, ast.Constant) and isinstance(annotation.value, str):
        try:
            inner = ast.parse(annotation.value, mode="eval").body
        except SyntaxError:
            return False  # a shape string such as " n dim", not an annotation
        return mentions_array(inner)
    return any(mentions_array(child) for child in ast.iter_child_nodes(annotation))


def _name_of(node: ast.expr) -> str:
    """The last component of a dotted name or call: ``dataclass`` for
    ``dataclasses.dataclass(frozen=True)``, ``""`` for anything else."""
    if isinstance(node, ast.Call):
        node = node.func
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return node.attr
    return ""


def is_frozen_dataclass(decorator: ast.expr) -> bool:
    """Whether `decorator` is ``dataclass(..., frozen=True, ...)`` in any spelling."""
    return (
        isinstance(decorator, ast.Call)
        and _name_of(decorator) == "dataclass"
        and any(
            k.arg == "frozen" and isinstance(k.value, ast.Constant) and k.value.value
            for k in decorator.keywords
        )
    )


def is_static_field(value: ast.expr | None) -> bool:
    """Whether `value` is a call ``eqx.field(..., static=True, ...)``."""
    if not isinstance(value, ast.Call) or _name_of(value.func) != "field":
        return False
    return any(
        k.arg == "static" and isinstance(k.value, ast.Constant) and k.value.value
        for k in value.keywords
    )


def fields(node: ast.ClassDef) -> list[tuple[str, ast.AnnAssign]]:
    """The annotated fields of the class body `node`, each with its name."""
    return [
        (stmt.target.id, stmt)
        for stmt in node.body
        if isinstance(stmt, ast.AnnAssign) and isinstance(stmt.target, ast.Name)
    ]


def named_tuple_problems(
    config: Config, path: Path, node: ast.ClassDef
) -> Iterator[str]:
    """The flagged lines of the ``NamedTuple`` class `node` in `path` under the
    repository's `NamedTupleRule`, one per condition that it breaks."""
    rule = config.namedtuple
    for entry in rule.banned_under:
        if in_scope(config.root, path, (entry,)):
            yield (
                f"{path}:{node.lineno}: {node.name}: a NamedTuple under {entry}/; an "
                "eqx.Module if JAX sees it, else a frozen dataclass"
            )
            break
    suffix = rule.allowed_suffix
    if suffix is not None and not node.name.endswith(suffix):
        yield (
            f"{path}:{node.lineno}: {node.name}: a NamedTuple outside the *{suffix} "
            "bundles; an eqx.Module if JAX sees it, else a frozen dataclass"
        )


def class_problems(config: Config, path: Path, node: ast.ClassDef) -> Iterator[str]:
    """The flagged lines of the class `node` in `path`."""
    is_frozen = any(is_frozen_dataclass(d) for d in node.decorator_list)
    if any(_name_of(b) == "NamedTuple" for b in node.bases):
        yield from named_tuple_problems(config, path, node)
    for field_name, f in fields(node):
        name = f"{node.name}.{field_name}"
        if not mentions_array(f.annotation):
            continue
        if is_frozen:
            yield (
                f"{path}:{f.lineno}: {name}: a frozen dataclass holds a jax.Array; "
                "an eqx.Module, or NumPy in the dataclass"
            )
        if is_static_field(f.value):
            yield (
                f"{path}:{f.lineno}: {name}: a static field holds a jax.Array; "
                "an array leaf instead"
            )


def problems(config: Config, path: Path) -> Iterator[str]:
    """Every flagged line of `path`, absolute or relative to the working directory, as
    ``file:line: <class>.<field>: <rule>``."""
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            yield from class_problems(config, path, node)


def main(config: Config, argv: list[str]) -> int:
    """Run the check over the clean paths under ``src``; return the exit code.

    The check takes no arguments; `argv` is parsed only to reject any.
    """
    argparse.ArgumentParser(
        prog="conv check containers", description=__doc__
    ).parse_args(argv)
    files = sorted(
        f
        for root in source_roots(config)
        for f in ([root] if root.is_file() else root.rglob("*.py"))
    )
    cwd = Path.cwd().resolve()
    found = [
        p for f in files for p in problems(config, f.relative_to(cwd, walk_up=True))
    ]
    for p in found:
        print(p)
    print(f"{len(found)} problem(s)")
    return 1 if found else 0
