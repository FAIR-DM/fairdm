"""An author-year citation style that puts citations in round brackets, as a paper does.

It lives in a module of its own because a dataclass defined in ``conf.py`` is created in
the ``builtins`` module, which Sphinx's configuration namespace falls back to, and that
leaves a ``__builtins__`` dictionary in ``builtins`` which the API reference's parser
cannot read.
"""

import dataclasses

import sphinxcontrib.bibtex.plugin
from sphinxcontrib.bibtex.style.referencing import BracketStyle
from sphinxcontrib.bibtex.style.referencing.author_year import AuthorYearReferenceStyle

NAME = "author_year_round"
"""The name the style is registered under, for ``bibtex_reference_style``."""


def round_brackets() -> BracketStyle:
    """Return brackets that open with ``(`` and close with ``)``."""
    return BracketStyle(left="(", right=")")


@dataclasses.dataclass
class RoundAuthorYearStyle(AuthorYearReferenceStyle):
    """Author-year citations, every kind of them in round brackets."""

    bracket_parenthetical: BracketStyle = dataclasses.field(
        default_factory=round_brackets
    )
    bracket_textual: BracketStyle = dataclasses.field(default_factory=round_brackets)
    bracket_author: BracketStyle = dataclasses.field(default_factory=round_brackets)
    bracket_label: BracketStyle = dataclasses.field(default_factory=round_brackets)
    bracket_year: BracketStyle = dataclasses.field(default_factory=round_brackets)


sphinxcontrib.bibtex.plugin.register_plugin(
    "sphinxcontrib.bibtex.style.referencing", NAME, RoundAuthorYearStyle
)
