"""Tests of `conventions.cli`: dispatch to a registered check or command, and the exit
code 2 of a wrong call."""

from pathlib import Path

import pytest
from conventions import cli
from conventions.config import Config


def record(calls: list[tuple[Config, list[str]]], code: int) -> cli.Entry:
    """A check that appends its configuration and arguments to `calls` and returns
    `code`."""

    def entry(config: Config, argv: list[str]) -> int:
        """Record the call."""
        calls.append((config, argv))
        return code

    return entry


@pytest.fixture
def repository(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A repository with the table, as the working directory."""
    (tmp_path / "pyproject.toml").write_text(
        '[tool.conventions]\npackage = "demo"\n', encoding="utf-8"
    )
    monkeypatch.chdir(tmp_path)
    return tmp_path


def test_a_check_receives_the_configuration_and_its_arguments(
    repository: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``conv check <name>`` passes the loaded configuration and the remaining
    arguments, options included, to the check, and returns its exit code."""
    calls: list[tuple[Config, list[str]]] = []
    monkeypatch.setitem(cli.CHECKS, "demo", record(calls, 1))
    assert cli.main(["check", "demo", "--fix", "a.py"]) == 1
    assert [(c.root, c.package, argv) for c, argv in calls] == [
        (repository.resolve(), "demo", ["--fix", "a.py"])
    ]


def test_a_command_receives_the_configuration_and_its_arguments(
    repository: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``conv <command>`` runs the command registered under that name."""
    calls: list[tuple[Config, list[str]]] = []
    monkeypatch.setitem(cli.COMMANDS, "demo-command", record(calls, 0))
    assert cli.main(["demo-command", "x"]) == 0
    assert [argv for _, argv in calls] == [["x"]]


def test_an_unknown_check_exits_2_and_lists_the_registered_names(
    repository: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """An unregistered check name exits with code 2 and names the registered checks."""
    monkeypatch.setattr(cli, "CHECKS", {"demo": record([], 0)})
    assert cli.main(["check", "nothing"]) == 2
    assert "registered: demo" in capsys.readouterr().err


def test_a_missing_table_exits_2_and_names_the_table(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Without a `[tool.conventions]` table above the working directory, a registered
    check exits with code 2 and the message names the table."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setitem(cli.CHECKS, "demo", record([], 0))
    assert cli.main(["check", "demo"]) == 2
    assert "[tool.conventions]" in capsys.readouterr().err
