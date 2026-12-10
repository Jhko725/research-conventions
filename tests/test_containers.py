"""Tests of `conventions.checks.containers`: each pattern of the container rule, the
three states of the `NamedTuple` rule, and the clean paths that the check walks."""

from pathlib import Path

import pytest
from conventions.checks import containers
from conventions.config import Config, NamedTupleRule


CLEAN_MODULE = """from dataclasses import dataclass
from typing import NamedTuple

import equinox as eqx
import numpy as np
from jax import Array


@dataclass(frozen=True)
class Record:
    values: np.ndarray
    run: Callable[[Array], Array]


class State(eqx.Module):
    x: Array
    method: str = eqx.field(static=True)


class ShiftParams(NamedTuple):
    shift: float
"""

PAIR = """from typing import NamedTuple


class Pair(NamedTuple):
    first: float
"""


def module(root: Path, relative: str, text: str) -> Path:
    """Write `text` to the file `relative` under `root` and return its path."""
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def found(config: Config, path: Path) -> list[str]:
    """The flagged lines of `path`, each without its ``file:`` prefix."""
    return [p.removeprefix(f"{path}:") for p in containers.problems(config, path)]


def test_a_clean_module_passes(tmp_path: Path) -> None:
    """A frozen dataclass of NumPy values with an ``Array`` only inside a
    ``Callable``, a module with an array leaf and a static string, and a
    ``NamedTuple`` with the allowed suffix give no problem."""
    config = Config(
        root=tmp_path.resolve(), package="demo", namedtuple=NamedTupleRule("Params")
    )
    path = module(tmp_path, "src/demo/clean.py", CLEAN_MODULE)
    assert found(config, path) == []


def test_a_frozen_dataclass_holding_an_array_is_flagged(tmp_path: Path) -> None:
    """A frozen dataclass whose field annotation mentions ``Array``, also inside a
    string annotation, is one problem per field."""
    path = module(
        tmp_path,
        "src/demo/bad.py",
        "import dataclasses\n\n\n@dataclasses.dataclass(frozen=True)\nclass Fit:\n"
        '    x: Float[Array, " n"]\n    y: "jax.Array"\n',
    )
    assert found(Config(root=tmp_path.resolve(), package="demo"), path) == [
        "6: Fit.x: a frozen dataclass holds a jax.Array; an eqx.Module, or NumPy in "
        "the dataclass",
        "7: Fit.y: a frozen dataclass holds a jax.Array; an eqx.Module, or NumPy in "
        "the dataclass",
    ]


def test_a_static_field_holding_an_array_is_flagged(tmp_path: Path) -> None:
    """A field whose default is ``eqx.field(static=True)`` and whose annotation
    mentions ``Array`` is one problem."""
    path = module(
        tmp_path,
        "src/demo/bad.py",
        "class Model(eqx.Module):\n    w: Array = eqx.field(static=True)\n",
    )
    assert found(Config(root=tmp_path.resolve(), package="demo"), path) == [
        "2: Model.w: a static field holds a jax.Array; an array leaf instead"
    ]


def test_without_a_named_tuple_rule_no_named_tuple_is_flagged(tmp_path: Path) -> None:
    """With neither `banned-under` nor `allowed-suffix` set, a ``NamedTuple`` of any
    name anywhere passes."""
    path = module(tmp_path, "src/demo/system/pair.py", PAIR)
    assert found(Config(root=tmp_path.resolve(), package="demo"), path) == []


def test_a_named_tuple_under_a_banned_path_is_flagged(tmp_path: Path) -> None:
    """A ``NamedTuple`` under a path of `banned-under` is one problem that names the
    path; the same class outside it passes."""
    config = Config(
        root=tmp_path.resolve(),
        package="demo",
        namedtuple=NamedTupleRule(banned_under=("src/demo/system",)),
    )
    inside = module(tmp_path, "src/demo/system/pair.py", PAIR)
    outside = module(tmp_path, "src/demo/analysis/pair.py", PAIR)
    assert found(config, inside) == [
        "4: Pair: a NamedTuple under src/demo/system/; an eqx.Module if JAX sees it, "
        "else a frozen dataclass"
    ]
    assert found(config, outside) == []


def test_a_named_tuple_without_the_allowed_suffix_is_flagged(tmp_path: Path) -> None:
    """With `allowed-suffix` set, a ``NamedTuple`` whose name does not end in it is
    one problem; one whose name does end in it passes."""
    config = Config(
        root=tmp_path.resolve(), package="demo", namedtuple=NamedTupleRule("Params")
    )
    path = module(tmp_path, "src/demo/pair.py", PAIR)
    assert found(config, path) == [
        "4: Pair: a NamedTuple outside the *Params bundles; an eqx.Module if JAX sees "
        "it, else a frozen dataclass"
    ]
    renamed = module(tmp_path, "src/demo/params.py", PAIR.replace("Pair", "PairParams"))
    assert found(config, renamed) == []


def test_the_check_walks_only_the_clean_paths_under_src(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """`main` reads the modules of the clean paths under ``src`` and skips a module
    outside them, and a clean path that does not exist yet."""
    bad = "class Model(eqx.Module):\n    w: Array = eqx.field(static=True)\n"
    module(tmp_path, "src/demo/core/model.py", bad)
    module(tmp_path, "src/demo/legacy/model.py", bad)
    module(tmp_path, "tests/test_model.py", bad)
    config = Config(
        root=tmp_path.resolve(),
        package="demo",
        clean=("src/demo/core", "src/demo/later", "tests"),
    )
    monkeypatch.chdir(tmp_path)
    assert containers.main(config, []) == 1
    assert capsys.readouterr().out.splitlines() == [
        "src/demo/core/model.py:2: Model.w: a static field holds a jax.Array; an "
        "array leaf instead",
        "1 problem(s)",
    ]
