"""Read the configuration of a repository from the `[tool.conventions]` table of its
`pyproject.toml`.

A check reads every fact about the repository it runs in, such as its package name or
the paths where the strict rules apply, from a `Config`, and holds no such fact itself.
`load` finds the repository root and builds the `Config`; only the command's `main`
calls it, so nothing reads the configuration at import.

The table's keys are those of `docs/coding-standards.md`, written with hyphens, and
each becomes the field of the same name with underscores. A key the table does not
define, at any depth, is a `ConfigError`, so that a misspelled key cannot be ignored
without a word. An example of a full table:

```toml
[tool.conventions]
package = "deep_isochron"
base = "master"
clean = ["src", "tests", "scripts"]
skip = ["isochron2pbvp"]

[tool.conventions.namedtuple]
allowed-suffix = "Params"
banned-under = []

[[tool.conventions.import-rules]]
directory = "system"
subpackage = "units"
libraries = ["pint"]
reason = "system/ imports `{name}`"

[tool.conventions.doc-types.dataset]
statuses = ["current", "superseded"]
headings = ["## Source", "## Contents"]
```
"""

import tomllib
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path
from types import MappingProxyType
from typing import Any


TABLE = "[tool.conventions]"
"""The name of the table, as a report writes it."""


class ConfigError(Exception):
    """The table `[tool.conventions]` is missing, or a value in it is wrong."""


@dataclass(frozen=True)
class NamedTupleRule:
    """Where a `NamedTuple` is allowed, from the table `namedtuple`.

    The containers check flags a `NamedTuple` that lies under one of `banned_under`, or
    whose name does not end in `allowed_suffix` when that is set. With neither set, it
    flags none.
    """

    allowed_suffix: str | None = None
    """The suffix that the name of every `NamedTuple` must end in, or ``None``."""
    banned_under: tuple[str, ...] = ()
    """The paths, relative to the root, under which no `NamedTuple` may be defined."""


@dataclass(frozen=True)
class ImportRule:
    """A directory of the package whose modules must not import certain names, from
    one entry of `import-rules`."""

    directory: str
    """The subpackage of the package whose modules the rule constrains."""
    subpackage: str
    """The subpackage of the package that `directory` must not import, or ``""``."""
    libraries: frozenset[str]
    """The top-level packages that `directory` must not import."""
    reason: str
    """The report text for a flagged import, with ``{name}`` for the imported name."""


@dataclass(frozen=True)
class DocType:
    """The statuses and required headings of one document type, from one entry of
    `doc-types`. An entry adds a type, or replaces those of a built-in type."""

    statuses: tuple[str, ...]
    """The values that the frontmatter field `status` may take."""
    headings: tuple[str, ...]
    """The required heading lines, such as ``"## Summary"``, in order."""


@dataclass(frozen=True)
class Config:
    """The configuration of one repository: its root and the values of its table."""

    root: Path
    """The repository root, the directory of the `pyproject.toml` with the table."""
    package: str
    """The import name of the package under `src/`."""
    base: str = "master"
    """The branch that a branch under review starts from, read as ``origin/<base>``."""
    clean: tuple[str, ...] = ("src", "tests", "scripts")
    """The paths, relative to the root, where the strict code checks apply."""
    skip: tuple[str, ...] = ()
    """Directory names that the spelling check skips, beside its built-in list."""
    namedtuple: NamedTupleRule = NamedTupleRule()
    """Where a `NamedTuple` is allowed."""
    import_rules: tuple[ImportRule, ...] = ()
    """The import rules of the dependencies check."""
    doc_types: Mapping[str, DocType] = field(
        default_factory=lambda: MappingProxyType({})
    )
    """The document types that this repository adds or replaces, by type name."""


def _check_keys(table: Mapping[str, Any], allowed: set[str], where: str) -> None:
    """Raise a `ConfigError` for a key of `table`, written at `where`, not in
    `allowed`."""
    unknown = sorted(set(table) - allowed)
    if unknown:
        raise ConfigError(
            f"unknown key(s) {', '.join(unknown)} in {where}; "
            f"the keys are {', '.join(sorted(allowed))}"
        )


def _string(table: Mapping[str, Any], key: str, where: str) -> str:
    """The string `table[key]`, or a `ConfigError` naming `where`."""
    value = table[key]
    if not isinstance(value, str):
        raise ConfigError(f"`{key}` in {where} must be a string, not {value!r}")
    return value


def _strings(table: Mapping[str, Any], key: str, where: str) -> tuple[str, ...]:
    """The list of strings `table[key]` as a tuple, or a `ConfigError` naming
    `where`."""
    value = table[key]
    if not isinstance(value, list) or not all(isinstance(v, str) for v in value):
        raise ConfigError(
            f"`{key}` in {where} must be a list of strings, not {value!r}"
        )
    return tuple(value)


def _table(value: Any, where: str) -> Mapping[str, Any]:
    """`value` if it is a table, or a `ConfigError` naming `where`."""
    if not isinstance(value, dict):
        raise ConfigError(f"{where} must be a table, not {value!r}")
    return value


def _require(table: Mapping[str, Any], required: set[str], where: str) -> None:
    """Raise a `ConfigError` for a key of `required` that `table`, written at `where`,
    lacks."""
    missing = sorted(required - set(table))
    if missing:
        raise ConfigError(f"{where} lacks the key(s) {', '.join(missing)}")


def _namedtuple_rule(value: Any) -> NamedTupleRule:
    """The `NamedTupleRule` of the table `namedtuple`."""
    where = "[tool.conventions.namedtuple]"
    table = _table(value, where)
    _check_keys(table, {"allowed-suffix", "banned-under"}, where)
    return NamedTupleRule(
        allowed_suffix=(
            _string(table, "allowed-suffix", where)
            if "allowed-suffix" in table
            else None
        ),
        banned_under=(
            _strings(table, "banned-under", where) if "banned-under" in table else ()
        ),
    )


def _import_rules(value: Any) -> tuple[ImportRule, ...]:
    """The `ImportRule` of each entry of the array `import-rules`."""
    if not isinstance(value, list):
        raise ConfigError(f"`import-rules` in {TABLE} must be an array of tables")
    rules = []
    for index, entry in enumerate(value):
        where = f"entry {index} of `import-rules`"
        table = _table(entry, where)
        keys = {"directory", "subpackage", "libraries", "reason"}
        _check_keys(table, keys, where)
        _require(table, keys, where)
        rules.append(
            ImportRule(
                directory=_string(table, "directory", where),
                subpackage=_string(table, "subpackage", where),
                libraries=frozenset(_strings(table, "libraries", where)),
                reason=_string(table, "reason", where),
            )
        )
    return tuple(rules)


def _doc_types(value: Any) -> Mapping[str, DocType]:
    """The `DocType` of each entry of the table `doc-types`, by type name."""
    types = {}
    for name, entry in _table(value, f"`doc-types` in {TABLE}").items():
        where = f"`doc-types.{name}`"
        table = _table(entry, where)
        _check_keys(table, {"statuses", "headings"}, where)
        _require(table, {"statuses", "headings"}, where)
        types[name] = DocType(
            statuses=_strings(table, "statuses", where),
            headings=_strings(table, "headings", where),
        )
    return MappingProxyType(types)


def _config(root: Path, table: Mapping[str, Any]) -> Config:
    """The `Config` of the repository at `root`, whose table `[tool.conventions]` is
    `table`; a key that `table` omits takes its default."""
    _check_keys(
        table,
        {"package", "base", "clean", "skip", "namedtuple", "import-rules", "doc-types"},
        TABLE,
    )
    _require(table, {"package"}, TABLE)
    values: dict[str, Any] = {"package": _string(table, "package", TABLE)}
    if "base" in table:
        values["base"] = _string(table, "base", TABLE)
    for key in ("clean", "skip"):
        if key in table:
            values[key] = _strings(table, key, TABLE)
    if "namedtuple" in table:
        values["namedtuple"] = _namedtuple_rule(table["namedtuple"])
    if "import-rules" in table:
        values["import_rules"] = _import_rules(table["import-rules"])
    if "doc-types" in table:
        values["doc_types"] = _doc_types(table["doc-types"])
    return Config(root=root, **values)


def load(start: Path | None = None) -> Config:
    """Find the repository root from `start` and read its `Config`.

    The root is the nearest directory, from `start` (the working directory by default)
    upward, whose `pyproject.toml` has a `[tool.conventions]` table. A
    `pyproject.toml` without the table is passed over.

    **Raises:**

    `ConfigError` when no directory has the table, when a `pyproject.toml` on the way
    is not valid TOML, or when the table lacks `package`, holds a key that it does not
    define, or holds a value of the wrong type.
    """
    start = (start or Path.cwd()).resolve()
    for directory in (start, *start.parents):
        pyproject = directory / "pyproject.toml"
        if not pyproject.is_file():
            continue
        try:
            document = tomllib.loads(pyproject.read_text(encoding="utf-8"))
        except tomllib.TOMLDecodeError as error:
            raise ConfigError(f"{pyproject} is not valid TOML: {error}") from error
        table = document.get("tool", {}).get("conventions")
        if table is not None:
            return _config(directory, _table(table, TABLE))
    raise ConfigError(
        f"no pyproject.toml with a {TABLE} table in {start} or a directory above it"
    )
