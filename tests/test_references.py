"""Tests of `conventions.bibliography`, the generator that `conv check references`
reads: the key of an entry with a ``key`` field, and the refusal of an entry with no
key."""

import pytest
from conventions import bibliography


def test_references_list_an_entry_with_a_key_field_under_that_key() -> None:
    """An entry with a `key` field and no author is listed under the field's value,
    and its reference opens with the title."""
    text = """@misc{auto07p,
  key = {AUTO-07p},
  title = {AUTO-07p: continuation and bifurcation software},
  url = {https://github.com/auto-07p/auto-07p},
}
"""
    assert bibliography.references(text) == [
        bibliography.Reference(
            "AUTO-07p",
            "AUTO-07p: continuation and bifurcation software. "
            "<https://github.com/auto-07p/auto-07p>",
        )
    ]


@pytest.mark.protects("an entry without a key could not be cited, and would vanish")
def test_references_reject_an_entry_with_neither_key_nor_author() -> None:
    """An entry with no `key` field and no author raises `ValueError`."""
    text = """@misc{anonymous,
  title = {A page with no author},
  year = {2020},
}
"""
    with pytest.raises(
        ValueError, match="entry .anonymous. has neither a `key` field nor"
    ):
        bibliography.references(text)
