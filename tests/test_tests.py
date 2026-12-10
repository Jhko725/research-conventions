"""Tests of `conventions.test_index` and `conventions.checks.tests`: the index line of
a test, and each rule of the test check on a planted violation."""

from pathlib import Path

import pytest
from conventions import test_index
from conventions.checks import tests
from conventions.config import Config


def test_index_lists_a_test_with_its_kinds_and_first_sentence(tmp_path: Path) -> None:
    """A `@given` test whose body uses `pytest.raises` is listed with both kinds and the
    first sentence of its docstring."""
    tests = tmp_path / "tests"
    tests.mkdir()
    (tests / "test_x.py").write_text(
        """from hypothesis import given, strategies as st
import pytest


@given(st.integers())
def test_y(n):
    \"\"\"The first sentence. The second sentence.\"\"\"
    with pytest.raises(ValueError):
        int("x")
""",
        encoding="utf-8",
    )
    assert [test_index.format_entry(e) for e in test_index.index(tmp_path)] == [
        "tests/test_x.py::test_y\tgiven,raises\t5\tThe first sentence."
    ]


CLEAN_HELPERS = """PRIVATE_IMPORTS = {"_kept": "a reason", "_kept_module": "a reason"}
"""

CLEAN_TEST = """import pytest
from demo.analysis import _kept, public


@pytest.mark.protects("a wrong number would go unnoticed")
def test_marked():
    with pytest.raises(ValueError):
        public()


from demo.analysis._kept_module import name
"""


def _repository(tmp_path: Path, test: str, helpers: str = CLEAN_HELPERS) -> Config:
    """The `Config` of the package ``demo`` at a repository root in `tmp_path` whose
    ``tests/`` holds `helpers` as ``helpers.py`` and `test` as ``test_x.py``."""
    directory = tmp_path / "tests"
    directory.mkdir()
    (directory / "helpers.py").write_text(helpers, encoding="utf-8")
    (directory / "test_x.py").write_text(test, encoding="utf-8")
    return Config(root=tmp_path, package="demo")


def test_test_check_passes_a_marked_raise_and_a_listed_private_import(
    tmp_path: Path,
) -> None:
    """A raise with its marker, a private name and an import from a private module, both
    listed in `PRIVATE_IMPORTS`, give no problem."""
    assert tests.problems(_repository(tmp_path, CLEAN_TEST)) == []


@pytest.mark.parametrize(
    ("before", "after", "line"),
    [
        ('@pytest.mark.protects("a wrong number would go unnoticed")\n', "", 5),
        ('protects("a wrong number would go unnoticed")', "protects()", 5),
        ('protects("a wrong number would go unnoticed")', 'protects("  ")', 5),
        (
            "    with pytest.raises(ValueError):\n        public()",
            "    public()",
            5,
        ),
        ("_kept, public", "_kept, _other, public", 2),
        (
            "_kept_module import name\n",
            "_kept_module import name\nimport demo.analysis._hidden\n",
            12,
        ),
    ],
    ids=[
        "raise-without-marker",
        "marker-without-reason",
        "marker-with-blank-reason",
        "marker-without-raise",
        "unlisted-private-import",
        "unlisted-private-module",
    ],
)
def test_test_check_flags_one_problem_per_violation(
    tmp_path: Path, before: str, after: str, line: int
) -> None:
    """Each violation of a rule of the check is one problem, on its line of
    ``tests/test_x.py``."""
    assert before in CLEAN_TEST
    found = tests.problems(_repository(tmp_path, CLEAN_TEST.replace(before, after)))
    assert [(p.path, p.line) for p in found] == [("tests/test_x.py", line)]


def test_test_check_flags_a_stale_private_import(tmp_path: Path) -> None:
    """A key of `PRIVATE_IMPORTS` that no file under ``tests/`` imports is one
    problem, on its line of ``tests/helpers.py``."""
    helpers = (
        "PRIVATE_IMPORTS = {\n"
        '    "_kept": "a reason",\n'
        '    "_gone": "a reason",\n'
        '    "_kept_module": "a reason",\n'
        "}\n"
    )
    found = tests.problems(_repository(tmp_path, CLEAN_TEST, helpers))
    assert [(p.path, p.line) for p in found] == [("tests/helpers.py", 3)]
