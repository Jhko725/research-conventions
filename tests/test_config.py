"""Tests of `conventions.config`: the defaults, the root search and the rejection of a
table that is wrong."""

from pathlib import Path

import pytest
from conventions.config import (
    Config,
    ConfigError,
    DocType,
    ImportRule,
    load,
    NamedTupleRule,
)


def write_table(directory: Path, table: str) -> Path:
    """Write a `pyproject.toml` whose text is `table` into `directory`, and return the
    directory."""
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "pyproject.toml").write_text(table, encoding="utf-8")
    return directory


def test_every_optional_key_takes_its_default(tmp_path: Path) -> None:
    """A table with `package` alone gives every other field its default."""
    write_table(tmp_path, '[tool.conventions]\npackage = "demo"\n')
    assert load(tmp_path) == Config(
        root=tmp_path.resolve(),
        package="demo",
        base="master",
        clean=("src", "tests", "scripts"),
        skip=(),
        namedtuple=NamedTupleRule(allowed_suffix=None, banned_under=()),
        import_rules=(),
        doc_types={},
    )


def test_every_key_is_read_into_its_field(tmp_path: Path) -> None:
    """Each key of a full table, entries of `import-rules` and `doc-types` included,
    is read into its field."""
    write_table(
        tmp_path,
        """
[tool.conventions]
package = "demo"
base = "main"
clean = ["src/demo/core", "tests"]
skip = ["vendor"]

[tool.conventions.namedtuple]
allowed-suffix = "Params"
banned-under = ["src/demo/system"]

[[tool.conventions.import-rules]]
directory = "system"
subpackage = "units"
libraries = ["pint", "unyt"]
reason = "system/ imports `{name}`"

[tool.conventions.doc-types.dataset]
statuses = ["current", "superseded"]
headings = ["## Source", "## Contents"]
""",
    )
    loaded = load(tmp_path)
    assert (loaded.base, loaded.clean, loaded.skip) == (
        "main",
        ("src/demo/core", "tests"),
        ("vendor",),
    )
    assert loaded.namedtuple == NamedTupleRule("Params", ("src/demo/system",))
    assert loaded.import_rules == (
        ImportRule(
            "system", "units", frozenset({"pint", "unyt"}), "system/ imports `{name}`"
        ),
    )
    assert loaded.doc_types == {
        "dataset": DocType(("current", "superseded"), ("## Source", "## Contents"))
    }


def test_the_root_is_found_from_a_subdirectory(tmp_path: Path) -> None:
    """The root is the nearest directory upward with the table, past a nearer
    `pyproject.toml` that has none."""
    root = write_table(tmp_path / "repo", '[tool.conventions]\npackage = "demo"\n')
    write_table(root / "sub", '[project]\nname = "other"\n')
    deep = root / "sub" / "deeper"
    deep.mkdir()
    assert load(deep).root == root.resolve()


@pytest.mark.protects("a misspelled key would be ignored and its rule not applied")
@pytest.mark.parametrize(
    "table",
    [
        'package = "demo"\nbases = "main"\n',
        'package = "demo"\n[tool.conventions.namedtuple]\nallowed-suffixes = "P"\n',
        'package = "demo"\n[[tool.conventions.import-rules]]\ndirectory = "a"\n'
        'subpackage = ""\nlibraries = []\nreason = "r"\nreasons = "r"\n',
        'package = "demo"\n[tool.conventions.doc-types.x]\nstatuses = []\n'
        "headings = []\nheading = []\n",
    ],
    ids=["top level", "namedtuple", "import-rules", "doc-types"],
)
def test_an_unknown_key_raises(tmp_path: Path, table: str) -> None:
    """A key that the table does not define raises at every depth."""
    write_table(tmp_path, "[tool.conventions]\n" + table)
    with pytest.raises(ConfigError, match="unknown key"):
        load(tmp_path)


@pytest.mark.protects("every check that names src/<package> would read a wrong path")
def test_a_missing_package_raises(tmp_path: Path) -> None:
    """A table without `package` raises."""
    write_table(tmp_path, '[tool.conventions]\nbase = "main"\n')
    with pytest.raises(ConfigError, match="package"):
        load(tmp_path)


@pytest.mark.protects("a string where a list belongs would be read letter by letter")
def test_a_value_of_the_wrong_type_raises(tmp_path: Path) -> None:
    """A string where a list of strings belongs raises."""
    write_table(tmp_path, '[tool.conventions]\npackage = "demo"\nclean = "src"\n')
    with pytest.raises(ConfigError, match="list of strings"):
        load(tmp_path)
