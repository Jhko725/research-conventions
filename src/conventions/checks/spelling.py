# From Jhko725/UniversalForceReconstruction scripts/checks/check_spelling.py at 37736a5.
"""Flag British spellings that a word list cannot cover.

`codespell` carries a 535-entry British-to-American list. It catches the irregulars and
the typos, and misses every productive form: the vocabulary of research code includes
the British spellings of `discretize`, `parametrize`, `orthogonalize`, `diagonalize`,
`linearize` and `vectorize`, none of which any list ships. The `-ise` family is regular
morphology, so a rule matches it; what is finite and enumerable is the set of words
where `-ise` is also correct in American English, and that is the exception list below.

Run both checks: `codespell` for the irregulars and for typos, this script for the
families.

Usage: ``conv check spelling path ...``, where a hook passes the tracked files of the
text types. A named file outside the scope (a skipped tree, a suffix that is not text)
is not checked. The skipped trees are `SKIP_PARTS` and the directory names of
`Config.skip`. Exits 1 when anything is flagged.
"""

from __future__ import annotations

import argparse
import re
from collections.abc import Iterator
from pathlib import Path

from conventions.config import Config


# Words whose `-ise` ending is correct in American English. Verbs of Latin (not Greek)
# origin, plus every noun and adjective the pattern would otherwise catch. Closed: the
# language does not coin new members.
ISE_IS_CORRECT: frozenset[str] = frozenset(
    """
    advertise advise anise apprise appraise arise braise bruise chaise chastise
    circumcise comprise compromise concise counterpoise cruise demise denoise despise
    devise disenfranchise disguise enfranchise enterprise excise exercise expertise
    franchise guise improvise incise likewise malaise mayonnaise merchandise mise
    moonrise mortise noise otherwise paradise poise porpoise praise precise premise
    prise promise raise reprise revise rise sunrise supervise surmise surprise
    televise tortoise treatise turquoise upraise valise wise
    """.split()
)

# The suffixes derived from an `-ise` verb. A word keeps its s in American English only
# when its verb is in the exception list: "advisable" and "improvisation" are correct
# because "advise" and "improvise" are.
DERIVED_FAMILY = re.compile(
    r"\b([A-Za-z]{3,}?)(isation|isations|isable|isability|isational)\b"
)
# The verb family, where the exception list applies.
ISE_FAMILY = re.compile(r"\b([A-Za-z]{2,}?)(ise|ises|ised|ising)\b")
# The Greek -lyse verbs (analyze, catalyze, dialyze, electrolyze, hydrolyze,
# paralyze) all take -yze in American English, with no exceptions. The plural suffix
# is left out of the rule on purpose: it is also the plural of -ysis, which is
# correct, and that plural is far more common in prose than the British third-person
# verb form.
YSE_FAMILY = re.compile(r"\b([A-Za-z]{3,}?)(yse|ysed|ysing)\b")  # codespell:ignore

# A line carrying either marker is skipped, so that a document quoting the spellings it
# describes does not trip the check. `codespell:ignore` is codespell's own directive
# (verified on 2.4.3), so one comment serves both checks.
IGNORE_MARKERS = ("spelling:ignore", "codespell:ignore")

TEXT_SUFFIXES = frozenset({".py", ".md", ".toml", ".yaml", ".yml", ".txt", ".cfg"})
# `changes` is `docs/changes/`: a landed change document records what was said, its
# review table holds the reviewer's words verbatim, and some lines quote a spelling as
# the thing that was fixed. Correcting those would erase the history they carry, so the
# directory is out of scope here exactly as it is for codespell. A repository adds its
# own directory names with `skip`.
SKIP_PARTS = frozenset(
    {
        ".git",
        ".venv",
        "node_modules",
        "__pycache__",
        "third_party",
        "icon",
        "notebooks",
        "changes",
    }
)


def _americanize(stem: str, suffix: str) -> str:
    """The American spelling of `stem + suffix`, with `s` replaced by `z`."""
    return stem + suffix.replace("is", "iz", 1).replace("ys", "yz", 1)


def check_text(text: str) -> Iterator[tuple[int, str, str]]:
    """Yield `(line number, found, suggested)` for every flagged word in `text`."""
    for number, line in enumerate(text.splitlines(), start=1):
        if any(marker in line for marker in IGNORE_MARKERS):
            continue
        for pattern, honor_exceptions in (
            (DERIVED_FAMILY, True),
            (ISE_FAMILY, True),
            (YSE_FAMILY, False),
        ):
            for match in pattern.finditer(line):
                stem, suffix = match.group(1), match.group(2)
                word = match.group(0)
                if honor_exceptions and stem.lower() + "ise" in ISE_IS_CORRECT:
                    continue
                if pattern is ISE_FAMILY and stem.lower().endswith("w"):
                    continue
                yield number, word, _americanize(stem, suffix)


def _in_scope(path: Path, skip: frozenset[str]) -> bool:
    """Whether `path` is a text file outside the trees named in `skip`.

    A hook names every tracked file of its types, so the skip applies here, to the names
    given, and `docs/changes/x.md` gets the same answer from a commit hook as from a
    check of the whole repository.
    """
    return path.suffix in TEXT_SUFFIXES and not skip.intersection(path.parts)


def main(config: Config, argv: list[str]) -> int:
    """Check the files named in `argv`; return 1 if any word is flagged."""
    parser = argparse.ArgumentParser(prog="conv check spelling", description=__doc__)
    parser.add_argument("paths", nargs="*", type=Path)
    arguments = parser.parse_args(argv)

    skip = SKIP_PARTS | frozenset(config.skip)
    root = Path.cwd()
    problems = 0
    for file in arguments.paths:
        if not _in_scope(file, skip):
            continue
        try:
            text = file.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for number, found, suggested in check_text(text):
            try:
                shown = file.relative_to(root)
            except ValueError:
                shown = file
            print(f"{shown}:{number}: {found} ==> {suggested}")
            problems += 1

    print(f"{problems} problem(s)")
    return 1 if problems else 0
