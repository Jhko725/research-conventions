"""Tests of `conventions.checks.docstrings`: each rule on a planted violation, a clean
module, and the clean paths that bound the check."""

from pathlib import Path

import pytest
from conventions.checks import docstrings
from conventions.config import Config


CLEAN_MODULE = '''"""A module."""


def _helper() -> int:
    """Return one.

    **Returns:**

    The number one.
    """
    return 1


class _Hidden:
    """A private class."""

    def __repr__(self) -> str:
        return "_Hidden()"
'''


def module(root: Path, relative: str, text: str) -> Path:
    """Write `text` to the file `relative` under `root` and return its path."""
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def found(root: Path, relative: str, text: str) -> list[str]:
    """The flagged lines of a module `relative` under `root` with the text `text`,
    each without its ``file:`` prefix, under the default clean paths."""
    path = module(root, relative, text)
    config = Config(root=root.resolve(), package="demo")
    return [p.removeprefix(f"{path}:") for p in docstrings.problems(config, path)]


def test_a_clean_module_passes(tmp_path: Path) -> None:
    """Headers on their own line before a blank line, private names with
    docstrings and an undocumented dunder give no problem."""
    assert found(tmp_path, "src/demo/clean.py", CLEAN_MODULE) == []


def test_text_after_a_header_is_flagged(tmp_path: Path) -> None:
    """A header line with text after the closing stars is one problem."""
    text = CLEAN_MODULE.replace("**Returns:**\n\n    The", "**Returns:** The")
    assert found(tmp_path, "src/demo/bad.py", text) == [
        "7: text after `**Returns:**` on the same line"
    ]


def test_a_header_without_a_blank_line_after_it_is_flagged(tmp_path: Path) -> None:
    """A header line followed directly by text is one problem."""
    text = CLEAN_MODULE.replace("**Returns:**\n\n", "**Returns:**\n")
    assert found(tmp_path, "src/demo/bad.py", text) == [
        "7: no blank line after `**Returns:**`"
    ]


def test_a_private_name_without_a_docstring_is_flagged_under_src(
    tmp_path: Path,
) -> None:
    """A private function without a docstring is one problem under ``src`` and none
    under ``tests``."""
    text = CLEAN_MODULE.replace('    """A private class."""\n\n', "")
    assert found(tmp_path, "src/demo/bad.py", text) == [
        "14: private class `_Hidden` has no docstring"
    ]
    assert found(tmp_path, "tests/test_bad.py", text) == []


def test_a_long_module_is_flagged_under_src(tmp_path: Path) -> None:
    """A module of 601 lines under ``src`` is one problem at its last line; one of
    600 lines passes, and so does a long module under ``tests``."""
    assert found(tmp_path, "src/demo/long.py", "x = 1\n" * 601) == [
        "601: module has 601 lines, over 600; split it by what serves what"
    ]
    assert found(tmp_path, "src/demo/fits.py", "x = 1\n" * 600) == []
    assert found(tmp_path, "tests/test_long.py", "x = 1\n" * 601) == []


def test_a_docstring_that_opens_with_a_plan_label_is_flagged(tmp_path: Path) -> None:
    """A docstring whose first line opens with a numbered label of a plan is one
    problem, under ``tests`` too."""
    text = 'def test_x():\n    """Item 4: the fit converges."""\n'
    assert found(tmp_path, "tests/test_x.py", text) == [
        "2: the docstring opens with the plan label `Item 4`; say what the code does"
    ]


def test_a_file_outside_the_clean_paths_is_not_checked(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """`main` skips a named file outside the clean paths and a file that is not
    Python."""
    bad = '"""Item 1: a label."""\n'
    module(tmp_path, "notebooks/x.py", bad)
    module(tmp_path, "src/demo/notes.md", bad)
    module(tmp_path, "scripts/x.py", bad)
    monkeypatch.chdir(tmp_path)
    config = Config(root=tmp_path.resolve(), package="demo")
    argv = ["notebooks/x.py", "src/demo/notes.md", "scripts/x.py"]
    assert docstrings.main(config, argv) == 1
    assert capsys.readouterr().out.splitlines() == [
        "scripts/x.py:1: the docstring opens with the plan label `Item 1`; say what "
        "the code does",
        "1 problem(s)",
    ]
