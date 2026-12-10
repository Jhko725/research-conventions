# From Jhko725/deep_isochron scripts/checks/check_docs.py at c5f3e5a.
"""Rule 6 of ``conv check docs``: an ADR agrees with itself, its successor and the
index.

A ``superseded`` ADR under ``docs/decisions`` carries ``superseded_by: ADR-<NNNN>``,
opens above *Context* with a sentence naming that ADR, and is linked under the
*Superseded* table of ``docs/index.md``; its successor exists and carries
``supersedes`` back. An ADR in force, which is every status other than ``superseded``,
carries no ``superseded_by`` and is linked under *In force*.

`adr_problems` is the rule. The document check calls it with the documents that it has
read, so this module reads no document itself except the index.
"""

from __future__ import annotations

import re
from collections.abc import Iterator
from dataclasses import dataclass
from itertools import chain, takewhile
from typing import TYPE_CHECKING

from conventions import markdown
from conventions.config import Config


if TYPE_CHECKING:
    from conventions.checks.docs import Document

ADR_ID = re.compile(r"^ADR-(\d{4})$")
ADR_FILE = re.compile(r"^(\d{4})-.+\.md$")


def opening(doc: Document) -> str:
    """The text of an ADR above its *Context* heading, without the headings."""
    sections = markdown.parse(doc.body).walk()
    above = takewhile(lambda section: section.title != "Context", sections)
    return "\n".join(section.text for section in above)


def section_links(index: markdown.Section, title: str) -> set[str]:
    """The ``decisions/`` link targets under the index heading titled `title`,
    relative to ``docs``."""
    section = index.find(title)
    if section is None:
        return set()
    links = (link for part in section.walk() for link in part.links)
    targets = (link.target.split("#", 1)[0].removeprefix("./") for link in links)
    return {target for target in targets if target.startswith("decisions/")}


@dataclass(frozen=True)
class Adr:
    """One ADR under ``docs/decisions``, with what rule 6 judges about it.

    `successor` and `predecessor` are the frontmatter ``superseded_by`` and
    ``supersedes`` as written, or ``""``; `opening` is the text above *Context*; and
    `under_in_force` and `under_superseded` say whether the index links the ADR under
    the table of that title.
    """

    number: str
    relative: str
    status: str
    successor: str
    predecessor: str
    opening: str
    under_in_force: bool
    under_superseded: bool

    @property
    def name(self) -> str:
        """The ADR's path relative to the root, as the messages name it."""
        return f"docs/{self.relative}"

    @property
    def in_force(self) -> bool:
        """Whether the ADR is in force: every status other than ``superseded``,
        ``amended`` included."""
        return self.status != "superseded"


def adr_records(docs: list[Document], config: Config) -> dict[str, Adr]:
    """The ADRs among `docs`, keyed by their four-digit number; the index is read only
    when there is one."""
    found = {
        match.group(1): doc
        for doc in docs
        if doc.relative.startswith("decisions/")
        and (match := ADR_FILE.match(doc.path.name))
    }
    if not found:
        return {}
    index = config.root / "docs" / "index.md"
    text = index.read_text(encoding="utf-8") if index.exists() else ""
    sections = markdown.parse(text)
    in_force = section_links(sections, "In force")
    superseded = section_links(sections, "Superseded")
    return {
        number: Adr(
            number=number,
            relative=doc.relative,
            status=doc.status,
            successor=str(doc.meta.get("superseded_by", "")),
            predecessor=str(doc.meta.get("supersedes", "")),
            opening=opening(doc),
            under_in_force=doc.relative in in_force,
            under_superseded=doc.relative in superseded,
        )
        for number, doc in found.items()
    }


def superseded_rules(adr: Adr, adrs: dict[str, Adr]) -> Iterator[str]:
    """A superseded ADR names an existing successor that names it back, and opens
    above *Context* with a sentence naming that successor."""
    if adr.in_force:
        return
    match = ADR_ID.match(adr.successor)
    if match is None:
        yield f"{adr.name}: superseded without `superseded_by: ADR-<NNNN>`"
        return
    later = adrs.get(match.group(1))
    if later is None:
        yield f"{adr.name}: `superseded_by` names a missing {adr.successor}"
    elif later.predecessor != f"ADR-{adr.number}":
        yield (
            f"{later.name}: lacks `supersedes: ADR-{adr.number}`,"
            f" which {adr.name} names as its successor"
        )
    if adr.successor not in adr.opening:
        yield f"{adr.name}: does not open, above Context, naming {adr.successor}"


def in_force_rules(adr: Adr) -> Iterator[str]:
    """An ADR in force carries no ``superseded_by`` and does not open with a
    redirect."""
    if not adr.in_force:
        return
    if adr.successor:
        yield f"{adr.name}: carries `superseded_by` with status `{adr.status}`"
    if re.search(r"superseded by", adr.opening, re.I):
        yield f"{adr.name}: opens with a redirect with status `{adr.status}`"


def placement_rules(adr: Adr) -> Iterator[str]:
    """The index links an ADR in force under *In force* only, and a superseded ADR
    under *Superseded* only."""
    if not adr.in_force and not adr.under_superseded:
        yield f"docs/index.md: {adr.name} is not under the Superseded table"
    if not adr.in_force and adr.under_in_force:
        yield f"docs/index.md: superseded {adr.name} is under the In force table"
    if adr.in_force and not adr.under_in_force:
        yield f"docs/index.md: {adr.name} is not under the In force table"
    if adr.in_force and adr.under_superseded:
        yield f"docs/index.md: {adr.name} in force is under the Superseded table"


def predecessor_rules(adr: Adr, adrs: dict[str, Adr]) -> Iterator[str]:
    """An ADR that supersedes another names an existing ADR that names it back."""
    if not adr.predecessor:
        return
    match = ADR_ID.match(adr.predecessor)
    earlier = adrs.get(match.group(1)) if match else None
    if earlier is None:
        yield f"{adr.name}: `supersedes` names a missing {adr.predecessor}"
    elif earlier.successor != f"ADR-{adr.number}":
        yield (
            f"{earlier.name}: lacks `superseded_by: ADR-{adr.number}`,"
            f" which {adr.name} names as its predecessor"
        )


def adr_problems(docs: list[Document], config: Config) -> Iterator[str]:
    """Rule 6: an ADR whose status, ``superseded_by``, ``supersedes``, opening line and
    index table disagree, ADR by ADR in the order of their numbers."""
    adrs = adr_records(docs, config)
    for _, adr in sorted(adrs.items()):
        yield from chain(
            superseded_rules(adr, adrs),
            in_force_rules(adr),
            placement_rules(adr),
            predecessor_rules(adr, adrs),
        )
