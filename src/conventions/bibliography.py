# From Jhko725/deep_isochron scripts/docs/generate_references.py at 3fc18c0.
"""Generate the bibliography page ``docs/references.md`` from ``docs/references.bib``.

The BibTeX file is the source: an entry is added there, and ``conv references`` rewrites
the page. Each entry is listed under its in-text key. An entry that carries a ``key``
field, such as a software or documentation page, is listed under that field's value,
and then needs neither an ``author`` nor a ``year``. Any other entry's key is derived
from its ``author`` and ``year`` fields by the rules of ``docs/document-conventions.md``
§ References: ``Author Year`` for one author, ``Author & Author Year`` for two,
``Author et al. Year`` for three or more. When two entries derive the same key, each
gets a letter suffix (``2001a``, ``2001b``) in the order of their titles, so that the
suffixes do not depend on the order of the entries in the file. An explicit ``key`` gets
no suffix: two entries with the same explicit key, or an explicit key equal to a derived
one, are an error. The ``key`` field names the entry and is not printed in its
reference, which opens with the authors, or with the title when there are none.

A surname is the BibTeX ``von`` and ``last`` parts of a name, with the braces removed;
no other LaTeX is decoded, so names and titles are written in Unicode in the ``.bib``
file.

The page keeps the frontmatter that every document carries, and its text names the
package of the repository (`Config.package`). Its ``updated`` date is the one already on
the page when the rest of the page is unchanged, and today's date otherwise, so that
running the generator twice changes nothing. The check ``conv check references``
imports `render` and fails when the page differs from it.

Usage: ``conv references`` (no arguments). Exits 1 when an entry cannot be parsed, when
an entry without a ``key`` field lacks an author or a year, or when two entries give the
same key.
"""

from __future__ import annotations

import argparse
import datetime
import re
from collections import defaultdict
from dataclasses import dataclass

import bibtexparser
from bibtexparser.middlewares import NameParts, SeparateCoAuthors, SplitNameParts
from bibtexparser.model import Entry

from conventions.config import Config


SOURCE = "docs/references.bib"
"""The BibTeX file, relative to the root."""
PAGE = "docs/references.md"
"""The generated page, relative to the root."""
_UPDATED = re.compile(r"^updated: (?P<date>\S+)$", re.MULTILINE)
_SUFFIXES = "abcdefghijklmnopqrstuvwxyz"
_HEADER = """\
---
type: reference
status: current
updated: {updated}
---

# References

The bibliography of `{package}`: every work that the documents,
docstrings and tests cite, one entry per key, sorted by key. This page is generated
from [`references.bib`](references.bib) by `conv references` and is not edited by
hand. The key grammar and the in-text form are in
[`document-conventions.md`](document-conventions.md) § References, and
`conv check references` fails on a key that has no entry here, or when this page
differs from the generator's output. An entry is one line that opens with the key in
bold, followed by the reference and its DOI or URL.
"""
_EMPTY = "The bibliography has no entry yet.\n"


@dataclass(frozen=True)
class Reference:
    """One entry of the bibliography, under the in-text key that cites it.

    **Attributes:**

    - `key`: the in-text key that the documents cite.
    - `line`: the entry line of the page, without the leading ``- **key** — ``.
    """

    key: str
    line: str


def _text(entry: Entry, field: str) -> str:
    """The value of `field` of `entry` with braces removed, or ``""`` when absent."""
    value = entry.fields_dict.get(field)
    return "" if value is None else str(value.value).replace("{", "").replace("}", "")


def _surname(name: NameParts) -> str:
    """The surname of a split BibTeX name: its ``von`` and ``last`` parts."""
    parts = [*name.von, *name.last]
    return " ".join(parts).replace("{", "").replace("}", "")


def _full_name(name: NameParts) -> str:
    """A split BibTeX name in reading order: first, von, last, then jr."""
    text = " ".join([*name.first, *name.von, *name.last])
    if name.jr:
        text += ", " + " ".join(name.jr)
    return text.replace("{", "").replace("}", "")


def _names(entry: Entry) -> list[NameParts]:
    """The split names of the ``author`` field of `entry`, or ``[]`` when absent."""
    authors = entry.fields_dict.get("author")
    return [] if authors is None else list(authors.value)


def _base_key(entry: Entry) -> str:
    """The in-text key of `entry` before any collision suffix: its ``key`` field when it
    has one, and otherwise the key derived from its authors and year.

    **Raises:**

    `ValueError` when the entry has no ``key`` field and no author, or an author but no
    ``key`` field and no year.
    """
    if explicit := _text(entry, "key"):
        return explicit
    names = _names(entry)
    year = _text(entry, "year")
    if not names:
        raise ValueError(f"entry {entry.key!r} has neither a `key` field nor an author")
    if not year:
        raise ValueError(f"entry {entry.key!r} has an author but no year and no `key`")
    surnames = [_surname(name) for name in names]
    if len(surnames) == 1:
        return f"{surnames[0]} {year}"
    if len(surnames) == 2:
        return f"{surnames[0]} & {surnames[1]} {year}"
    return f"{surnames[0]} et al. {year}"


def _authors(entry: Entry) -> str:
    """The authors of `entry` in reading order, joined by commas and a final "and", or
    ``""`` when it has none."""
    names = [_full_name(name) for name in _names(entry)]
    if len(names) <= 1:
        return "".join(names)
    return ", ".join(names[:-1]) + " and " + names[-1]


def _line(entry: Entry) -> str:
    """The reference of `entry` as one line: authors, year, title, venue, DOI or URL.

    Without authors, the line opens with the title and the year follows it; without a
    year, the year is left out.
    """
    year = f" ({year})" if (year := _text(entry, "year")) else ""
    title = _text(entry, "title")
    parts: list[str] = []
    if authors := _authors(entry):
        parts.append(f"{authors}{year}.")
        if title:
            parts.append(f"{title}.")
    elif title or year:
        parts.append(f"{title}{year}.".lstrip())
    venue = _text(entry, "journal") or _text(entry, "booktitle")
    venue = venue or _text(entry, "publisher")
    if venue:
        details = [f"*{venue}*"]
        details += [d for d in (_text(entry, "volume"), _text(entry, "pages")) if d]
        parts.append(", ".join(details) + ".")
    if doi := _text(entry, "doi"):
        parts.append(f"<https://doi.org/{doi}>")
    elif url := _text(entry, "url"):
        parts.append(f"<{url}>")
    if note := _text(entry, "note"):
        parts.append(f"{note}.")
    return " ".join(parts)


def references(text: str) -> list[Reference]:
    """The entries of the BibTeX `text`, each under its in-text key, sorted by key.

    **Raises:**

    `ValueError` when a block of `text` does not parse, an entry without a ``key``
    field has no author or no year, two entries give the same ``key`` field, or a
    ``key`` field equals a key derived from authors and year. The message names the
    BibTeX keys of the entries.
    """
    library = bibtexparser.parse_string(
        text, append_middleware=[SeparateCoAuthors(), SplitNameParts()]
    )
    if library.failed_blocks:
        # bibtexparser counts lines from 0 and may not know a block's line.
        lines = ", ".join(
            "?" if block.start_line is None else str(block.start_line + 1)
            for block in library.failed_blocks
        )
        raise ValueError(f"BibTeX blocks that do not parse, starting at lines {lines}")
    groups: defaultdict[str, list[Entry]] = defaultdict(list)
    explicit: list[Entry] = []
    for entry in library.entries:
        key = _base_key(entry)
        if _text(entry, "key"):
            explicit.append(entry)
        else:
            groups[key].append(entry)
    found = _suffixed(groups)
    for entry in explicit:
        key = _text(entry, "key")
        other = found.get(key) or (groups[key][0] if key in groups else None)
        if other is not None:
            raise ValueError(
                f"entries {other.key!r} and {entry.key!r} both give the key {key!r}"
            )
        found[key] = entry
    return [Reference(key, _line(found[key])) for key in sorted(found)]


def _suffixed(groups: dict[str, list[Entry]]) -> dict[str, Entry]:
    """The entries of `groups`, each under its derived key: the group's key for a group
    of one, and the key with a letter suffix, in the order of the titles, for a larger
    group."""
    found: dict[str, Entry] = {}
    for base, entries in groups.items():
        if len(entries) == 1:
            found[base] = entries[0]
            continue
        entries.sort(key=lambda entry: (_text(entry, "title").lower(), entry.key))
        for suffix, entry in zip(_SUFFIXES, entries, strict=False):
            found[base + suffix] = entry
    return found


def render(text: str, updated: str, package: str) -> str:
    """The page ``docs/references.md`` for the BibTeX `text`, dated `updated`, whose
    text names the package `package`."""
    found = references(text)
    body = "".join(f"- **{r.key}** — {r.line}\n" for r in found) if found else _EMPTY
    return _HEADER.format(updated=updated, package=package) + "\n" + body


def page_date(page: str) -> str | None:
    """The ``updated`` date in the frontmatter of `page`, or ``None`` when absent."""
    match = _UPDATED.search(page)
    return match.group("date") if match else None


def main(config: Config, argv: list[str]) -> int:
    """Rewrite ``docs/references.md`` from ``docs/references.bib``; return 1 on an
    entry that cannot be listed.

    The command takes no arguments; `argv` is parsed only to reject any.
    """
    argparse.ArgumentParser(prog="conv references", description=__doc__).parse_args(
        argv
    )
    source = (config.root / SOURCE).read_text(encoding="utf-8")
    page = config.root / PAGE
    current = page.read_text(encoding="utf-8") if page.exists() else ""
    try:
        kept = page_date(current)
        if kept is not None and render(source, kept, config.package) == current:
            return 0
        today = datetime.date.today().isoformat()
        page.write_text(render(source, today, config.package), "utf-8")
    except ValueError as error:
        print(f"{SOURCE}: {error}")
        return 1
    return 0
