"""Tests of `conventions.checks.docs`: each of the eight rules on a planted violation in
an otherwise clean repository, and the document types that `Config.doc_types` adds or
replaces."""

from collections.abc import Mapping
from pathlib import Path

import pytest
from conventions.checks import docs
from conventions.config import Config, DocType


def write(root: Path, relative: str, text: str) -> Path:
    """Write `text` to `relative` under `root`, creating its directories."""
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def document(type_: str, status: str, body: str = "", **fields: str) -> str:
    """A document with the frontmatter `type_`, `status` and `fields`, then `body`."""
    extra = "".join(f"{key}: {value}\n" for key, value in fields.items())
    return f"---\ntype: {type_}\nstatus: {status}\n{extra}---\n\n# Title\n\n{body}"


def templates(forms: Mapping[str, tuple[str, ...]]) -> str:
    """A conventions body with one fenced ``markdown`` template for each form."""
    fences = (
        "```markdown\n" + "".join(f"{h}  what it holds\n" for h in headings) + "```\n"
        for headings in forms.values()
    )
    return "\n".join(fences)


def build(
    root: Path,
    documents: Mapping[str, str],
    forms: Mapping[str, tuple[str, ...]] = docs.REQUIRED_HEADINGS,
    unlinked: tuple[str, ...] = (),
) -> Config:
    """Write a repository whose documents pass every rule, beside `documents`, with a
    template for each of `forms`; the index links every document but `unlinked`."""
    base = {
        "roadmap.md": document("roadmap", "current", "## Done\n\n| Date |\n|---|\n"),
        "architecture.md": document("architecture", "current"),
        "document-conventions.md": document("guide", "current", templates(forms)),
    }
    every = {**base, **documents}
    for relative, text in every.items():
        write(root, f"docs/{relative}", text)
    links = "".join(
        f"- [{relative}]({relative})\n"
        for relative in every
        if relative not in unlinked
    )
    write(root, "docs/index.md", document("index", "current", links))
    return Config(root=root.resolve(), package="demo")


def problems(config: Config, capsys: pytest.CaptureFixture[str]) -> list[str]:
    """The problems that `docs.main` prints for `config`, without their prefix."""
    docs.main(config, [])
    lines = capsys.readouterr().out.splitlines()
    return [line.removeprefix("PROBLEM: ") for line in lines[:-1]]


CHANGE = "".join(f"{heading}\n\n" for heading in docs.REQUIRED_HEADINGS["change"])
"""The body of a change document with every required heading."""


def test_a_clean_repository_passes(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """A repository whose documents follow every rule gives no problem."""
    config = build(tmp_path, {"changes/a.md": document("change", "landed", CHANGE)})
    assert docs.main(config, []) == 0
    assert capsys.readouterr().out == "5 document(s) checked, 0 problem(s)\n"


def test_rule_1_flags_a_status_that_the_type_does_not_allow(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """A ``guide`` with the status ``merged`` is flagged with the allowed statuses."""
    config = build(tmp_path, {"g.md": document("guide", "merged")})
    assert problems(config, capsys) == [
        "docs/g.md: status `merged` not allowed for type `guide`"
        " (`tentative`, `current`)"
    ]


def test_rule_2_flags_a_missing_required_heading(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """A change document without ``## Tests`` is flagged."""
    body = CHANGE.replace("## Tests\n", "")
    config = build(tmp_path, {"changes/a.md": document("change", "landed", body)})
    assert problems(config, capsys) == [
        "docs/changes/a.md: required heading `## Tests` missing"
    ]


def test_rule_3_flags_a_document_that_the_index_does_not_link(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """A document that ``docs/index.md`` does not link is flagged."""
    config = build(tmp_path, {"g.md": document("guide", "current")}, unlinked=("g.md",))
    assert problems(config, capsys) == ["docs/index.md does not link g.md"]


def test_rule_4_flags_a_ledger_that_is_not_chronological(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """A Done row dated before the row above it is flagged."""
    ledger = "## Done\n\n| Date |\n|---|\n| 2026-12-02 |\n| 2026-12-01 |\n"
    config = build(tmp_path, {"roadmap.md": document("roadmap", "current", ledger)})
    assert problems(config, capsys) == [
        "docs/roadmap.md Done ledger is not chronological: 2026-12-01 after"
        " 2026-12-02 (append at the end)"
    ]


def test_rule_5_flags_a_package_directory_that_the_architecture_does_not_name(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """A directory of ``src/<package>`` that holds a module is flagged until the
    architecture document names it, by a backticked path or in a fenced tree."""
    write(tmp_path, "src/demo/systems/forms/a.py", "")
    config = build(tmp_path, {})
    assert problems(config, capsys) == [
        "docs/architecture.md does not name the directory systems/forms/"
    ]
    tree = "```text\ndemo/\n└── systems/\n    └── forms/\n```\n"
    write(tmp_path, "docs/architecture.md", document("architecture", "current", tree))
    assert problems(config, capsys) == []


def test_rule_6_flags_a_superseded_adr_without_its_successor(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """A superseded ADR without ``superseded_by``, linked under *Superseded*, is
    flagged for the missing field only."""
    decision = "".join(f"{h}\n\n" for h in docs.REQUIRED_HEADINGS["decision"])
    config = build(
        tmp_path,
        {"decisions/0001-a.md": document("decision", "superseded", decision)},
        unlinked=("decisions/0001-a.md",),
    )
    index = tmp_path / "docs" / "index.md"
    index.write_text(
        index.read_text(encoding="utf-8")
        + "\n## Superseded\n\n- [ADR-0001](decisions/0001-a.md)\n",
        encoding="utf-8",
    )
    assert problems(config, capsys) == [
        "docs/decisions/0001-a.md: superseded without `superseded_by: ADR-<NNNN>`"
    ]


def test_rule_7_flags_an_unconfirmed_marker_in_a_settled_document(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """An ``[unconfirmed]`` marker in an ``agreed`` design is flagged with its line;
    the marker in code font is a mention and passes."""
    body = "A claim [unconfirmed].\n\nThe marker `[unconfirmed]` is removed.\n"
    config = build(tmp_path, {"design/a.md": document("design", "agreed", body)})
    assert problems(config, capsys) == [
        "docs/design/a.md:8: `[unconfirmed]` in a document with status `agreed`"
    ]


def test_rule_8_flags_a_form_that_no_template_quotes(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """A form of the required headings without a template is flagged."""
    forms = {k: v for k, v in docs.REQUIRED_HEADINGS.items() if k != "paper"}
    config = build(tmp_path, {}, forms=forms)
    headings = " / ".join(docs.REQUIRED_HEADINGS["paper"])
    assert problems(config, capsys) == [
        "docs/document-conventions.md: 0 template(s) quote the required headings of"
        f" `paper`: {headings}"
    ]


DATASET = DocType(statuses=("current", "superseded"), headings=("## 1. Origin",))
"""A document type that no built-in table has."""


def test_a_doc_types_entry_adds_a_type(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """A ``dataset`` entry makes the type and its status valid, requires its heading in
    a document, and requires a template that quotes it."""
    forms = {**docs.REQUIRED_HEADINGS, "dataset": DATASET.headings}
    config = build(tmp_path, {"d.md": document("dataset", "superseded")}, forms=forms)
    vocabulary, template = problems(config, capsys)
    assert vocabulary.startswith("docs/d.md: type `dataset` not in [")
    assert template == (
        "docs/document-conventions.md: a template quotes no form of"
        " REQUIRED_HEADINGS: ## 1. Origin"
    )
    config = Config(root=config.root, package="demo", doc_types={"dataset": DATASET})
    assert problems(config, capsys) == [
        "docs/d.md: required heading `## 1. Origin` missing"
    ]


def test_a_doc_types_entry_replaces_a_built_in_types_headings(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """An entry for ``change`` replaces its statuses and headings: a document with only
    the new heading passes, the old statuses are refused, and the template of the new
    form replaces that of the old one."""
    change = DocType(statuses=("open", "closed"), headings=("## Summary",))
    forms = {**docs.REQUIRED_HEADINGS, "change": change.headings}
    config = build(
        tmp_path,
        {
            "changes/a.md": document("change", "open", "## Summary\n"),
            "changes/b.md": document("change", "landed", "## Summary\n"),
        },
        forms=forms,
    )
    config = Config(root=config.root, package="demo", doc_types={"change": change})
    assert problems(config, capsys) == [
        "docs/changes/b.md: status `landed` not allowed for type `change`"
        " (`open`, `closed`)"
    ]


def test_a_doc_types_entry_without_headings_removes_a_built_in_types_headings(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """An entry for ``change`` with no headings leaves the type without required
    headings: a change document without headings passes, and no template quotes the
    form."""
    change = DocType(statuses=("landed",), headings=())
    forms = {k: v for k, v in docs.REQUIRED_HEADINGS.items() if k != "change"}
    config = build(
        tmp_path, {"changes/a.md": document("change", "landed")}, forms=forms
    )
    config = Config(root=config.root, package="demo", doc_types={"change": change})
    assert problems(config, capsys) == []
