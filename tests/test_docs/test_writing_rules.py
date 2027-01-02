"""The developer and user pages keep to the writing rules a script can check.

The rules are in ``tests/test_docs/writing_rules.py``. Section 11 of
``docs/contributing/standards/documentation.md`` lists them, and what is still checked only in
review.
"""

import pytest

from tests.test_docs.writing_rules import ALLOW, DOCS, RULES, Page, pages


def test_every_page_keeps_to_the_writing_rules():
    found = [
        f"{page.name}:{line}: {message}"
        for page in pages()
        for rule in RULES
        for line, message in rule(page)
    ]

    assert not found, "\n".join(found)


def test_the_generated_api_reference_is_left_out():
    names = {page.name for page in pages()}

    assert not [name for name in names if name.startswith("framework/reference/api/")]
    assert "portal-developers/guides/settings.md" in names


def broken(name, text):
    """Return the messages every rule gives a page of the given text."""
    page = Page.from_text(DOCS / name, text)
    return [message for rule in RULES for _, message in rule(page)]


GUIDE = "portal-developers/guides/example.md"


@pytest.mark.parametrize(
    ("name", "text", "expected"),
    [
        (GUIDE, "# T\n\nLead.\n\nSee [the guide](other.md).\n", "only points at a link"),
        (GUIDE, "# T\n\nLead with [a link](other.md).\n", "a link in the page's lead"),
        (GUIDE, "# T\n\nThis page lists things.\n", "says what the page covers"),
        (GUIDE, "# T\n\nLead.\n\n:::{admonition}\nBody\n:::\n", "without a title"),
        (GUIDE, "# T\n\nLead.\n\n:::{note}\nBody\n:::\n", "a bare {note}"),
        (
            GUIDE,
            "# T\n\nLead.\n\n"
            + ":::{admonition} A\n:class: note\n\nBody\n:::\n\n" * 4,
            "notes on the page",
        ),
        (GUIDE, "# T\n\nLead.\n\n## One two three four five six\n\nText.\n", "words"),
        (GUIDE, "# T\n\nLead.\n\n## A\n\n### B\n\nText.\n", "directly by a subheading"),
        (GUIDE, "# T\n\nLead, simply put.\n", "the word 'simply'"),
        (GUIDE, "# T\n\nLead; and more.\n", "a semicolon"),
        (GUIDE, "# T\n\nLead.\n\n```{literalinclude} x.py\n:pyobject: X\n```\n", "pyobject"),
        (GUIDE, "# T\n\nLead.\n\n```python\nimport fairdm\n```\n", "Python block"),
        (GUIDE, "# T\n\nLead.\n\n```bash\npython manage.py migrate\n```\n", "command"),
        ("users/tutorial/2-go.md", "# Go on\n\nLead.\n", "start with its number"),
        ("users/how-to/do-it.md", "# Do it\n\nLead.\n", "The result"),
    ],
)
def test_each_rule_finds_its_break(name, text, expected):
    messages = broken(name, text)

    assert any(expected in message for message in messages), messages


@pytest.mark.parametrize(
    "text",
    [
        "# T\n\nLead.\n\n```bash\ndocker compose exec django python manage.py migrate\n```\n",
        "# T\n\nLead.\n\n```bash\ndocker compose exec -e DJANGO_ENV=development django "
        "python manage.py seed_overviews\n```\n",
        "# T\n\nLead.\n\nThe image runs `python manage.py migrate` first.\n",
        "# T\n\nLead.\n\nThe thumbnails come from easy-thumbnails.\n",
        "# T\n\nLead.\n\nThe page says **Too many requests just now.**\n",
        "# T\n\nLead.\n\n```bash\nls; pwd\n```\n",
    ],
)
def test_what_the_rules_allow_passes(text):
    assert broken(GUIDE, text) == []


def test_a_reviewed_exception_is_never_reported():
    text = f"# T\n\nLead.\n\nA line that is simply right. {ALLOW}\n"

    assert broken(GUIDE, text) == []


def test_a_troubleshooting_entry_needs_no_result_section():
    assert broken("users/how-to/fix-a-thing.md", "# Fix a thing\n\nLead.\n") == []
