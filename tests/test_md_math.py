"""Tests of `conventions.checks.md_math`: each rule of the frontmatter and of the math
on a planted violation, and a clean document passing through `main`."""

from pathlib import Path

import pytest
from conventions.checks import md_math
from conventions.config import Config


def write(root: Path, relative: str, text: str) -> Path:
    """Write `text` to `relative` under `root`, creating its directories."""
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def test_a_frontmatter_that_is_not_yaml_is_flagged() -> None:
    """A block that YAML cannot parse is reported with the parser's first line."""
    problems = md_math.frontmatter_problems("type: [unclosed")
    assert len(problems) == 1
    assert problems[0].startswith("frontmatter is not valid YAML: ")


def test_a_frontmatter_without_a_required_key_is_flagged() -> None:
    """Each of ``type``, ``status`` and ``updated`` that the block lacks is named."""
    assert md_math.frontmatter_problems("type: guide") == [
        "frontmatter lacks `status`",
        "frontmatter lacks `updated`",
    ]


def test_sources_as_a_flow_list_are_flagged() -> None:
    """``sources`` written as a flow list is refused, since it splits at every comma;
    the same items as a block list pass."""
    head = "type: guide\nstatus: current\nupdated: 2026-12-10\n"
    assert md_math.frontmatter_problems(head + "sources: [a (b, c), d]") == [
        "frontmatter `sources` is a flow list; write a block list of quoted items"
    ]
    assert md_math.frontmatter_problems(head + 'sources:\n  - "a (b, c)"') == []


def test_display_math_inside_a_paragraph_is_flagged() -> None:
    """A ``$$...$$`` formula inside a paragraph is reported with the paragraph's
    head."""
    assert md_math.paragraph_problems("Then $$y$$ holds.") == [
        "display math inside a paragraph: Then $$y$$ holds.…"
    ]


def test_an_inline_span_that_markdown_consumes_is_flagged() -> None:
    """A span that Markdown turns into a link target no longer counts as a span."""
    assert md_math.paragraph_problems("[$a$]($b$)") == [
        "2 inline spans became 1 after Markdown: [$a$]($b$)…"
    ]


def test_an_inline_span_that_markdown_changes_is_flagged() -> None:
    r"""A ``\,`` inside a span is a Markdown escape, so the span loses its
    backslash."""
    assert md_math.paragraph_problems(r"Take $a\,b$ here.") == [
        r"inline span changed by Markdown: $a\,b$ -> $a,b$"
    ]


def test_main_passes_a_clean_document_and_reads_only_the_frontmatter_of_a_plan(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """A document whose math survives passes; a plan with broken math in its body
    passes, since only its frontmatter is checked; a file outside ``docs`` is not
    counted."""
    head = "---\ntype: guide\nstatus: current\nupdated: 2026-12-10\n---\n"
    write(tmp_path, "docs/a.md", head + "\nTake $a \\thinspace b$.\n\n$$\nx\n$$\n")
    write(tmp_path, "docs/plans/b.md", head + "\nThen $$y$$ holds.\n")
    write(tmp_path, "README.md", "Then $$y$$ holds.\n")
    monkeypatch.chdir(tmp_path)
    config = Config(root=tmp_path.resolve(), package="demo")
    assert md_math.main(config, ["docs/a.md", "docs/plans/b.md", "README.md"]) == 0
    assert capsys.readouterr().out == "2 file(s) checked, 0 problem(s)\n"
