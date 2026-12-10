"""Tests of `conventions.checks.spelling`: each family of British spellings on a planted
word, the exceptions and markers that pass, and the skipped trees."""

from pathlib import Path

import pytest
from conventions.checks import spelling
from conventions.config import Config


def flagged(text: str) -> list[tuple[int, str, str]]:
    """The flagged words of `text`, each with its line and suggestion."""
    return list(spelling.check_text(text))


def test_clean_text_passes() -> None:
    """American spellings, words whose ``-ise`` is also American, the plural of an
    ``-ysis`` noun and a short stem give no problem."""
    text = (
        "We normalize the data and analyze it, raise an error, and advise a\n"
        "precise exercise; the analyses are otherwise wise.\n"
    )
    assert flagged(text) == []


def test_the_ise_family_is_flagged() -> None:
    """A British ``-ise`` verb form is flagged with its ``-ize`` spelling."""
    text = (
        "We normalise.\nIt was discretised and is parametrising.\n"  # codespell:ignore
    )
    assert flagged(text) == [
        (1, "normalise", "normalize"),  # codespell:ignore
        (2, "discretised", "discretized"),  # codespell:ignore
        (2, "parametrising", "parametrizing"),  # codespell:ignore
    ]


def test_a_suffix_of_an_excepted_verb_is_not_flagged() -> None:
    """A word derived from a verb of the exception list keeps its s: "advisable" comes
    from "advise", and "improvisation" from "improvise"."""
    text = "It is advisable to keep the improvisation revisable.\n"
    assert flagged(text) == []


def test_the_derived_suffixes_are_flagged() -> None:
    """An ``-isation`` or ``-isable`` word is flagged with its ``-iz`` spelling."""
    text = "The organisation is realisable.\n"  # codespell:ignore
    assert flagged(text) == [
        (1, "organisation", "organization"),  # codespell:ignore
        (1, "realisable", "realizable"),  # codespell:ignore
    ]


def test_the_yse_family_is_flagged() -> None:
    """A British ``-yse`` verb form is flagged with its ``-yze`` spelling."""
    text = "We analysed it.\n"  # codespell:ignore
    assert flagged(text) == [(1, "analysed", "analyzed")]  # codespell:ignore


def test_a_line_with_an_ignore_marker_is_skipped() -> None:
    """A line carrying ``spelling:ignore`` is not checked."""
    text = "normalise  # spelling:ignore\n"  # codespell:ignore
    assert flagged(text) == []


def test_main_skips_the_built_in_and_configured_trees_but_not_plans(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """`main` skips a file under ``changes``, under a directory of `Config.skip` and
    with a suffix that is not text, and checks a file under ``docs/plans``."""
    word = "normalise\n"  # codespell:ignore
    paths = [
        "docs/changes/a.md",
        "legacy/b.py",
        "docs/c.rst",
        "docs/plans/d.md",
    ]
    for relative in paths:
        (tmp_path / relative).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / relative).write_text(word, encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    config = Config(root=tmp_path.resolve(), package="demo", skip=("legacy",))
    assert spelling.main(config, paths) == 1
    assert capsys.readouterr().out.splitlines() == [
        "docs/plans/d.md:1: normalise ==> normalize",  # codespell:ignore
        "1 problem(s)",
    ]
