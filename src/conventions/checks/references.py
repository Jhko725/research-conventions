# From Jhko725/deep_isochron scripts/checks/check_references.py at 3fc18c0.
"""Check that every citation and every relative link in the tree resolves.

A citation resolves to an entry in ``docs/references.bib``; a relative Markdown link
resolves to a file in the repository.

A citation is an author-year key for one author, for two authors joined by ``&``, or
for more with ``et al.``, optionally followed by a locator after a comma. A line that
carries the marker ``references:ignore`` is not checked, as these examples show:

    Lust 2001                                         references:ignore
    Langfield et al. 2014                             references:ignore
    (Wilson & Moehlis 2016, Eq. 7)                    references:ignore
    (Lust 2001, Eq. 10; Kvalheim & Revzen 2021)       references:ignore

The bibliography ``docs/references.bib`` has one entry per key, the key derived
from the entry's authors and year by `conventions.bibliography` (or given by the entry's
``key`` field), and this check fails on any key in the documents, docstrings or tests
that is not an entry there. It also lists the entries that nothing cites, as
information rather than failure, so that the bibliography can be pruned by hand.

The page ``docs/references.md`` is generated from the ``.bib`` file, and this check
fails when the page differs from the generator's output, apart from its ``updated``
date; ``conv references`` rewrites it. This check writes nothing.

The check catches a paper cited under more than one form (the full author list, the
surnames joined by en dashes, or the ``et al.`` form) and a document that carries its
own reference list.

A relative link is a Markdown link ``[text](target)`` whose target is not a URL or a
bare ``#anchor``; the target, percent-decoded and without its ``#anchor``, must name an
existing file or directory relative to the linking file. Links are read from the
section tree of `conventions.markdown`, each with its line, so a link quoted inside
fenced or inline code is not checked. The document conventions make the first mention
of an ADR, design document or code file in a section a link, so a renamed file or a
mistyped name fails here rather than leaving a dead pointer.

Under ``docs/design/`` the provenance labels are ``[cited]``, ``[cited via X]``,
``[code]`` and ``[deduced]``; the italic forms ``*cited*``, ``*deduced*`` and
``*secondary*`` are refused.

A line carrying ``references:ignore`` is skipped. ``docs/changes/`` and ``docs/plans/``
are skipped as a whole: landed change documents and committed plans are records of what
was said.

Usage: ``conv check references [path ...]``, where a hook passes every tracked Python
and Markdown file; with no path, every file in the scope (`scope`) is checked. A named
file outside the scope, or in a skipped directory, is not checked. The entries that
nothing cites are those that the checked files do not cite, so the list is complete
only when every file is checked. Exits 1 on an unresolved key, a broken link, an italic
provenance label, an entry that the generator cannot list, or a page that differs from
the generated one.
"""

from __future__ import annotations

import argparse
import re
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from pathlib import Path

from conventions import bibliography, markdown
from conventions.config import Config


SKIPPED_DIRS = ("docs/changes", "docs/plans")
IGNORE_MARKER = "references:ignore"
LABEL_SCOPE = "docs/design"
OLD_LABEL = re.compile(r"\*(cited|deduced|secondary)\*")
TEXT_SUFFIXES = frozenset({".py", ".md"})

# A surname: a capitalized word (accented letters included), after any number of
# lowercase particles from a fixed list (de Boor, van der Pol, de la Llave). Hyphenated
# and apostrophized surnames are allowed.
_PARTICLE = r"(?:de|den|der|van|von|di|da|la|le|del|della)"
_SURNAME = rf"(?:{_PARTICLE}\s+)*[A-Z][\w'’\-]+"
# A key: one surname, two joined by ``&``, or one followed by ``et al.``; then a year
# from 1800 to 2099, with an optional letter suffix, and not the start of an ISO date
# (``2026-10-03``).
# The spaces inside a key may be line breaks, since prose is wrapped at 88 columns.
KEY = re.compile(
    rf"\b(?P<key>{_SURNAME}(?:\s+&\s+{_SURNAME}|\s+et al\.)?"
    r"\s+(?:1[89]|20)\d{2}[a-z]?)\b(?!-\d)"
)
# A target with a scheme (``https:``, ``mailto:``) or a bare anchor is not checked.
EXTERNAL = re.compile(r"^(?:[a-z][a-z0-9+.-]*:|#)")


def scope(config: Config) -> tuple[str, ...]:
    """The files checked, relative to the root: a directory covers every file under
    it."""
    return (
        "docs",
        f"src/{config.package}",
        "tests",
        "scripts",
        "README.md",
        "CLAUDE.md",
    )


def stale_page(config: Config, source: str) -> bool:
    """Whether ``docs/references.md`` differs from the page that the generator renders
    from the BibTeX `source`, dated as the page is dated."""
    path = config.root / bibliography.PAGE
    page = path.read_text(encoding="utf-8") if path.exists() else ""
    updated = bibliography.page_date(page)
    return (
        updated is None or bibliography.render(source, updated, config.package) != page
    )


def scope_files(config: Config) -> Iterator[Path]:
    """Every file in the scope, the files under each directory in sorted order."""
    for entry in scope(config):
        path = config.root / entry
        yield from [path] if path.is_file() else sorted(path.rglob("*"))


def in_scope(file: Path, config: Config) -> bool:
    """Whether `file` is a ``.py`` or ``.md`` file in the scope, outside the skipped
    directories, and not the bibliography itself."""
    if file.suffix not in TEXT_SUFFIXES or file.resolve() == (
        config.root / bibliography.PAGE
    ):
        return False
    try:
        relative = file.resolve().relative_to(config.root).as_posix()
    except ValueError:
        return False
    return any(
        relative == entry or relative.startswith(entry + "/") for entry in scope(config)
    ) and not any(relative.startswith(skipped + "/") for skipped in SKIPPED_DIRS)


def citations(file: Path) -> list[tuple[int, str]]:
    """``(line number, key)`` for every citation key in ``file``.

    The file is scanned as one string so that a key wrapped over a line break still
    matches; the key is reported with its spaces collapsed. A line carrying the ignore
    marker contributes no key.
    """
    text = file.read_text(encoding="utf-8")
    lines = text.splitlines()
    found = []
    for match in KEY.finditer(text):
        number = text.count("\n", 0, match.start()) + 1
        if IGNORE_MARKER in lines[number - 1]:
            continue
        found.append((number, " ".join(match.group("key").split())))
    return found


def broken_links(file: Path) -> list[tuple[int, str]]:
    """``(line number, target)`` for every relative link in the Markdown `file` whose
    target does not exist. A line carrying the ignore marker contributes nothing."""
    if file.suffix != ".md":
        return []
    text = file.read_text(encoding="utf-8")
    lines = text.splitlines()
    links = (link for part in markdown.parse(text).walk() for link in part.links)
    return [
        (link.line, link.target)
        for link in links
        if IGNORE_MARKER not in lines[link.line - 1]
        and not EXTERNAL.match(link.target)
        and not (file.parent / link.target.split("#", 1)[0]).exists()
    ]


def old_labels(file: Path) -> list[tuple[int, str]]:
    """The italic provenance labels of `file`, ``(line number, label)`` each, which
    the document conventions replace with ``[cited]``, ``[cited via X]`` and
    ``[deduced]``. A line carrying the ignore marker contributes nothing."""
    lines = file.read_text(encoding="utf-8").splitlines()
    return [
        (number, match.group(0))
        for number, line in enumerate(lines, 1)
        if IGNORE_MARKER not in line
        for match in OLD_LABEL.finditer(line)
    ]


@dataclass(frozen=True)
class ScanResult:
    """What the scanned files hold, each flagged item as ``file:line: what``: the
    citations whose key the bibliography lacks, the broken relative links and the
    italic provenance labels under `LABEL_SCOPE`; and every cited key."""

    unresolved: list[str]
    broken: list[str]
    labels: list[str]
    cited: set[str]


def scan(files: Iterable[Path], known: set[str], root: Path) -> ScanResult:
    """Read the citations, the relative links and the provenance labels of `files`,
    each under the repository root `root`, where `known` holds the keys of the
    bibliography."""
    found = ScanResult([], [], [], set())
    for file in files:
        relative = file.resolve().relative_to(root).as_posix()
        for number, key in citations(file):
            found.cited.add(key)
            if key not in known:
                found.unresolved.append(f"{relative}:{number}: {key}")
        for number, target in broken_links(file):
            found.broken.append(f"{relative}:{number}: broken link {target}")
        if relative.startswith(LABEL_SCOPE + "/"):
            for number, label in old_labels(file):
                found.labels.append(f"{relative}:{number}: italic label {label}")
    return found


def print_report(found: ScanResult, uncited: list[str], stale: bool) -> None:
    """Print each flagged line of `found`, the `uncited` keys of the bibliography, the
    counts, and whether the generated page is `stale`."""
    for line in found.unresolved + found.broken + found.labels:
        print(line)
    if uncited:
        print(f"uncited entries in {bibliography.SOURCE}:")
        for key in uncited:
            print(f"  {key}")
    if found.unresolved:
        print(f"{len(found.unresolved)} citation(s) not in the bibliography")
    if found.broken:
        print(f"{len(found.broken)} broken relative link(s)")
    if found.labels:
        print(f"{len(found.labels)} italic provenance label(s) under {LABEL_SCOPE}")
    if stale:
        print(
            f"{bibliography.PAGE} differs from the page "
            f"generated from {bibliography.SOURCE}; "
            "run `conv references`"
        )


def main(config: Config, argv: list[str]) -> int:
    """Check the files named in `argv`, or every file in the scope when none is named;
    return 1 if anything is flagged."""
    parser = argparse.ArgumentParser(
        prog="conv check references", description=__doc__.splitlines()[0]
    )
    parser.add_argument("paths", nargs="*", type=Path)
    arguments = parser.parse_args(argv)

    source = (config.root / bibliography.SOURCE).read_text(encoding="utf-8")
    try:
        known = {reference.key for reference in bibliography.references(source)}
    except ValueError as error:
        print(f"{bibliography.SOURCE}: {error}")
        return 1
    stale = stale_page(config, source)
    files = arguments.paths or scope_files(config)
    found = scan((f for f in files if in_scope(f, config)), known, config.root)
    print_report(found, sorted(known - found.cited), stale)
    if found.unresolved or found.broken or found.labels or stale:
        return 1
    print(f"all {len(found.cited)} cited keys resolve; no broken relative links")
    return 0
