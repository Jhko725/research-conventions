"""Tests of the parts of `conventions.checks.handoff` that read text: the mentions of a
handoff document, the matcher of ``-k`` expressions and the findings for a path. They
need no repository state."""

import pytest
from conventions import markdown
from conventions.checks import handoff


HANDOFF = """# Plan

Edit `a/b.py:3-5`. Add `c/d.md` (new). Then `just check`.

| File | Note |
|---|---|
| `e/f.py` (new) | `g/h.py` |

```bash
uv run just test dev tests/test_x.py::test_y -k "alpha and not beta" \\
    --maxfail=1
```
"""


def test_mentions_carry_their_lines_and_new_markers() -> None:
    """Each mention keeps its document line, and `(new)` exempts its own unit."""
    mentions = handoff.collect_mentions(markdown.parse(HANDOFF))
    assert [(p.line, p.path, p.numbers, p.new) for p in mentions.paths] == [
        (3, "a/b.py", (3, 5), False),
        (3, "c/d.md", (), True),
        (7, "e/f.py", (), True),
        (7, "g/h.py", (), False),
    ]
    assert [(r.line, r.name) for r in mentions.recipes] == [(3, "check"), (10, "test")]
    assert [(s.file, s.name) for s in mentions.selectors] == [
        ("tests/test_x.py", "test_y")
    ]
    assert [(e.expression, e.files) for e in mentions.expressions] == [
        ("alpha and not beta", ("tests/test_x.py",))
    ]


@pytest.mark.parametrize(
    ("expression", "node_id", "expected"),
    [
        ("alpha and not beta", "tests/t.py::test_Alpha", True),
        ("alpha and not beta", "tests/t.py::test_alpha_beta", False),
        ("(alpha or beta) and t.py", "tests/t.py::test_beta[1]", True),
    ],
)
def test_keyword_matcher_follows_pytest(
    expression: str, node_id: str, expected: bool
) -> None:
    """The matcher agrees with pytest's `-k` semantics on and, or, not and groups."""
    assert handoff.keyword_matcher(expression)(node_id) is expected


@pytest.mark.protects(
    "an expression that does not parse would stop the check instead of being "
    "reported as a finding at its line"
)
def test_keyword_matcher_rejects_an_unparsable_expression() -> None:
    """An expression that ends in an operator raises `ValueError`."""
    with pytest.raises(ValueError, match="does not parse"):
        handoff.keyword_matcher("alpha and")


def test_path_findings_flag_a_missing_file_and_a_line_past_the_end() -> None:
    """A missing file and a line past the end are each one finding."""
    ref = handoff.PathRef(4, "a/b.py", (2, 9), False)
    assert handoff.path_findings(ref, None) == [
        handoff.Finding(4, "`a/b.py` does not exist")
    ]
    assert len(handoff.path_findings(ref, 5)) == 1
    assert handoff.path_findings(ref, 9) == []
