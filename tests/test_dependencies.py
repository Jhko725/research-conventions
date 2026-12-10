"""Tests of `conventions.checks.dependencies`: the import rules of `Config.import_rules`
on every form of a forbidden import."""

from pathlib import Path

import pytest
from conventions.checks import dependencies
from conventions.config import Config, ImportRule


def config_with_rules(root: Path) -> Config:
    """A `Config` of the package ``demo`` at `root` with two import rules:
    ``measurement/`` must not import ``instruments``, and ``training/`` must not
    import ``units`` or a unit library."""
    return Config(
        root=root,
        package="demo",
        import_rules=(
            ImportRule(
                directory="measurement",
                subpackage="instruments",
                libraries=frozenset(),
                reason="measurement/ imports `{name}` (the measurement rule)",
            ),
            ImportRule(
                directory="training",
                subpackage="units",
                libraries=frozenset({"astropy", "unxt", "pint"}),
                reason="training/ imports `{name}` (the units rule)",
            ),
        ),
    )


@pytest.mark.parametrize(
    "source",
    [
        "from demo.instruments import read_curve",
        "import demo.instruments.nanosurf",
        "from ..instruments import read_curve",
        "from .. import instruments",
    ],
)
def test_measurement_rule_flags_every_form_of_an_instruments_import(
    tmp_path: Path, source: str
) -> None:
    """A module of `measurement/` that imports `instruments` is flagged, absolute or
    relative; the same module importing `units` is not."""
    config = config_with_rules(tmp_path)
    module = tmp_path / "src" / "demo" / "measurement" / "example.py"
    file = tmp_path / "example.py"
    file.write_text(source + "\n")
    imported = dependencies.imports(file)
    flagged = list(
        dependencies.directory_problems(config, module, "example.py", imported)
    )
    assert len(flagged) == 1
    assert "(the measurement rule)" in flagged[0]
    assert not list(
        dependencies.directory_problems(
            config, module, "example.py", [(1, "demo.units", 0)]
        )
    )


@pytest.mark.parametrize(
    "source",
    [
        "from demo.units import Scales",
        "import demo.units.quantities",
        "from ..units import Scales",
        "from .. import units",
        "import pint",
        "from astropy import units",
    ],
)
def test_training_rule_flags_every_form_of_a_units_import(
    tmp_path: Path, source: str
) -> None:
    """A module of `training/` that imports `units` or a unit library is flagged,
    absolute or relative; the same module importing `system` is not."""
    config = config_with_rules(tmp_path)
    module = tmp_path / "src" / "demo" / "training" / "example.py"
    file = tmp_path / "example.py"
    file.write_text(source + "\n")
    imported = dependencies.imports(file)
    flagged = list(
        dependencies.directory_problems(config, module, "example.py", imported)
    )
    assert len(flagged) == 1
    assert flagged[0].startswith("example.py:1: training/ imports")
    assert "(the units rule)" in flagged[0]
    assert not list(
        dependencies.directory_problems(
            config, module, "example.py", [(1, "demo.system", 0)]
        )
    )
