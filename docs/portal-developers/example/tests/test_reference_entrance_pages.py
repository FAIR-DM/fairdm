"""The entrance pages reference holds: `reference/entrance-pages.md`.

The template names, stylesheets, components and blocks the page quotes, the lines the
pane shows, and every template the page includes.
"""

import re
from pathlib import Path

import pytest
from django.conf import settings
from django.template import engines
from django.template.loader import get_template, render_to_string
from django.test import RequestFactory

from fairdm.utils.context_processors import fairdm

ROOT = Path(__file__).resolve().parents[4]
EXAMPLE = ROOT / "docs" / "portal-developers" / "example"
REFERENCE = ROOT / "docs" / "portal-developers" / "reference"
PAGE = (REFERENCE / "entrance-pages.md").read_text(encoding="utf-8")
TEMPLATES = ROOT / "fairdm" / "templates"
BASE = (TEMPLATES / "mvp_accounts" / "entrance" / "base.html").read_text()
ASIDE = (TEMPLATES / "cotton" / "entrance" / "aside.html").read_text()
EXAMPLE_BASE = (
    EXAMPLE / "sediments" / "templates" / "mvp_accounts" / "entrance" / "base.html"
).read_text()


# FairDM's layout less its comment, which the example leaves out.
BASE_WITHOUT_COMMENT = re.sub(
    r"\n{% comment %}.*?{% endcomment %}\n|\n *{#.*?#}", "", BASE, flags=re.S
)


def includes(text):
    return [
        (REFERENCE / path).resolve()
        for path in re.findall(r"\{literalinclude\} (\S+)", text)
    ]


def stylesheets(text):
    return re.findall(r"{% static '([^']+)' %}", text)


def table(header):
    block = re.search(
        rf"^\| {re.escape(header)} \|.*\n\|[-| ]+\|\n((?:\|.*\n)+)", PAGE, re.M
    )
    return [
        [cell.strip() for cell in row.strip().strip("|").split("|")]
        for row in block.group(1).splitlines()
    ]


class TestTheIncludedTemplates:
    """Each template the page includes compiles, and is one a portal may replace."""

    @pytest.mark.parametrize("path", includes(PAGE), ids=lambda p: p.name)
    def test_the_template_compiles(self, path):
        engines["django"].from_string(path.read_text(encoding="utf-8"))

    def test_the_page_includes_the_two_templates_a_portal_replaces(self):
        root = EXAMPLE / "sediments" / "templates"
        replaced = {
            codes[0]
            for codes in (re.findall(r"`([^`]+)`", r[0]) for r in table("Template"))
        }

        assert {p.relative_to(root).as_posix() for p in includes(PAGE)} == replaced
        assert all((TEMPLATES / name).exists() for name in replaced)


class TestTheLayout:
    """FairDM's layout template holds what the page says it does."""

    def test_it_links_the_four_stylesheets_the_page_names(self):
        named = re.search(r"its own stylesheets, (.*?), because", PAGE).group(1)

        assert stylesheets(BASE) == re.findall(r"`([^`]+)`", named)
        assert stylesheets(EXAMPLE_BASE) == stylesheets(BASE)

    def test_it_draws_the_split_layout_over_the_two_backgrounds(self):
        assert "<c-sign-in.split" in BASE
        assert BASE.index("<c-background.aurora") < BASE.index("<c-background.grid")
        assert get_template("cotton/sign_in/split.html")

    def test_it_extends_the_layout_whose_blocks_the_page_names(self):
        layout = get_template("mvp_accounts/entrance/layout.html")
        blocks = re.findall(r"{% block (\w+)", Path(layout.origin.name).read_text())

        assert '{% extends "mvp_accounts/entrance/layout.html" %}' in BASE
        assert {"logo", "heading", "providers", "content", "footer"} <= set(blocks)
        assert "{{ block.super }}" in BASE

    def test_the_example_puts_the_pane_on_the_leading_edge(self):
        assert "<c-sign-in.split reverse " in EXAMPLE_BASE
        assert EXAMPLE_BASE.replace(" reverse", "") == BASE_WITHOUT_COMMENT


class TestThePane:
    """The pane takes the four values the page names and shows its lines."""

    def test_it_declares_the_values_it_receives(self):
        row = next(r for r in table("Template") if "aside" in r[0])

        assert re.search(r"<c-vars (.*?) />", ASIDE).group(1).split() == re.findall(
            r"`(\w+)`", row[2]
        )

    def test_the_eyebrow_is_fixed_text(self):
        assert '{% translate "Research data portal" %}' in ASIDE
        assert 'The fixed text "Research data portal".' in PAGE

    def test_the_name_is_a_paragraph_and_the_description_and_authority_are_optional(
        self,
    ):
        bare = render_to_string("cotton/entrance/aside.html", {"name": "Cores"})
        full = render_to_string(
            "cotton/entrance/aside.html",
            {
                "name": "Cores",
                "description": "Lake cores.",
                "authority": "GFZ",
                "authority_url": "https://www.gfz.de/",
            },
        )

        assert "<h1" not in full and ">Cores</p>" in full
        assert "Lake cores." in full and "Run by" not in bare
        assert '<a class="link" href="https://www.gfz.de/">GFZ</a>' in full

    def test_the_name_falls_back_to_the_site_name(self):
        assert settings.PAGE_CONFIG["brand"]["text"] == settings.SITE_NAME

    @pytest.mark.django_db
    def test_the_context_processor_gives_the_layout_its_values(self):
        context = fairdm(RequestFactory().get("/"))

        assert {"identity", "config", "page_config"} <= set(context)
        assert context["config"]["portal_description"] == getattr(
            settings, "PORTAL_DESCRIPTION", None
        )
        assert {"dataset", "authority"} == set(context["identity"])
