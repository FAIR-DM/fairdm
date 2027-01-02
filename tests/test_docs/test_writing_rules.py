"""The developer and user pages keep to the writing rules a script can check.

The rules are in ``tests/test_docs/writing_rules.py``. Section 11 of
``docs/contributing/standards/documentation.md`` lists them, and what is still
checked only in review.
"""

import pytest

from tests.test_docs.writing_rules import ALLOW, DOCS, RULES, Page, pages

GUIDE = "portal-developers/guides/example.md"
LEAD = "# T\n\nLead.\n\n"
FOUR_NOTES = ":::{admonition} A\n:class: note\n\nBody\n:::\n\n" * 4

BREAKS = [
    (GUIDE, LEAD + "See [the guide](other.md).\n", "only points at a link"),
    (GUIDE, "# T\n\nLead with [a link](other.md).\n", "a link in the page's lead"),
    (GUIDE, "# T\n\nThis page lists things.\n", "says what the page covers"),
    (GUIDE, LEAD + ":::{admonition}\nBody\n:::\n", "without a title"),
    (GUIDE, LEAD + ":::{note}\nBody\n:::\n", "a bare {note}"),
    (GUIDE, LEAD + FOUR_NOTES, "notes on the page"),
    (GUIDE, LEAD + "## One two three four five six\n\nText.\n", "more than five"),
    (GUIDE, LEAD + "## A\n\n### B\n\nText.\n", "directly by a subheading"),
    (GUIDE, "# T\n\nLead, simply put.\n", "the word 'simply'"),
    (GUIDE, "# T\n\nLead; and more.\n", "a semicolon"),
    (GUIDE, LEAD + "```{literalinclude} x.py\n:pyobject: X\n```\n", "pyobject"),
    (GUIDE, LEAD + "```python\nimport fairdm\n```\n", "Python block"),
    (GUIDE, LEAD + "```bash\npython manage.py migrate\n```\n", "command"),
    ("users/tutorial/2-go.md", "# Go on\n\nLead.\n", "start with its number"),
    ("users/how-to/do-it.md", "# Do it\n\nLead.\n", "The result"),
]

ALLOWED = [
    LEAD + "```bash\ndocker compose exec django python manage.py migrate\n```\n",
    LEAD + "```bash\ndocker compose exec -e DJANGO_ENV=development django "
    "python manage.py seed_overviews\n```\n",
    LEAD + "The image runs `python manage.py migrate` first.\n",
    LEAD + "The thumbnails come from easy-thumbnails.\n",
    LEAD + "The page says **Too many requests just now.**\n",
    LEAD + "```bash\nls; pwd\n```\n",
]


def broken(name, text):
    """Return the messages every rule gives a page of the given text."""
    page = Page.from_text(DOCS / name, text)
    return [message for rule in RULES for _, message in rule(page)]


class TestThePages:
    def test_every_page_keeps_to_the_writing_rules(self):
        found = [
            f"{page.name}:{line}: {message}"
            for page in pages()
            for rule in RULES
            for line, message in rule(page)
        ]

        assert not found, "\n".join(found)

    def test_the_generated_api_reference_is_left_out(self):
        names = {page.name for page in pages()}

        assert not [n for n in names if n.startswith("framework/reference/api/")]
        assert "portal-developers/guides/settings.md" in names


class TestTheRules:
    @pytest.mark.parametrize(("name", "text", "expected"), BREAKS)
    def test_each_rule_finds_its_break(self, name, text, expected):
        messages = broken(name, text)

        assert any(expected in message for message in messages), messages

    @pytest.mark.parametrize("text", ALLOWED)
    def test_what_the_rules_allow_passes(self, text):
        assert broken(GUIDE, text) == []

    def test_a_reviewed_exception_is_never_reported(self):
        text = f"{LEAD}A line that is simply right. {ALLOW}\n"

        assert broken(GUIDE, text) == []

    def test_a_troubleshooting_entry_needs_no_result_section(self):
        text = "# Fix a thing\n\nLead.\n"

        assert broken("users/how-to/fix-a-thing.md", text) == []
