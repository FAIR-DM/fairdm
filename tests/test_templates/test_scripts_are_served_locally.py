"""Pages load scripts, stylesheets and fonts from FairDM itself, no inline handler."""

import re
from pathlib import Path

import pytest
from django.conf import settings
from django.contrib.staticfiles import finders

import fairdm

INLINE_HANDLER = re.compile(r"\son(?:click|change|submit|load|input|keydown|keyup)\s*=")

STYLESHEET_LINK = re.compile(r"""<link\b[^>]*\brel=["']stylesheet["'][^>]*>""")

CSS_ADDRESS = re.compile(r"""(?:url\(\s*|@import\s+)["']?([^"')\s]+)""")

OTHER_HOST = re.compile(r"""<(?:script|link)\b[^>]*\s(?:src|href)=["']https?://""")

LIBRARY_FILES = [
    "libs/htmx/htmx.min.js",
    "libs/echarts/echarts.min.js",
    "libs/maplibre-gl/maplibre-gl.js",
    "libs/maplibre-gl/maplibre-gl.css",
    "libs/bootstrap-icons/bootstrap-icons.min.css",
    "libs/bootstrap-icons/fonts/bootstrap-icons.woff2",
    "libs/bootstrap-icons/fonts/bootstrap-icons.woff",
    "js/page-actions.js",
]


class TestScriptsAreServedLocally:
    def test_no_template_carries_an_inline_event_handler(self):
        root = Path(fairdm.__file__).parent
        offenders = [
            str(path.relative_to(root))
            for path in root.rglob("*.html")
            if INLINE_HANDLER.search(path.read_text())
        ]

        assert offenders == []

    def test_every_script_a_page_loads_ships_with_fairdm(self):
        missing = [name for name in LIBRARY_FILES if finders.find(name) is None]

        assert missing == []

    def test_no_template_loads_a_script_or_stylesheet_from_another_host(self):
        root = Path(fairdm.__file__).parent
        offenders = [
            str(path.relative_to(root))
            for path in root.rglob("*.html")
            if OTHER_HOST.search(path.read_text())
        ]

        assert offenders == []

    def test_a_stylesheet_does_not_ask_for_a_file_on_another_host(self):
        root = Path(fairdm.__file__).parent / "static"
        offenders = [
            f"{path.relative_to(root)}: {address}"
            for path in root.rglob("*.css")
            for address in CSS_ADDRESS.findall(path.read_text())
            if re.match(r"(?:https?:)?//", address)
        ]

        assert offenders == []

    def test_the_icon_stylesheet_is_a_file_fairdm_ships(self):
        assert finders.find(settings.MVP_CONFIG["icon_stylesheet"]) is not None

    def test_every_font_the_icon_stylesheet_names_ships_with_fairdm(self):
        sheet = Path(finders.find(settings.MVP_CONFIG["icon_stylesheet"]))
        names = {
            address.split("?")[0]
            for address in CSS_ADDRESS.findall(sheet.read_text())
            if address.startswith("fonts/")
        }

        assert names
        assert [n for n in names if not (sheet.parent / n).is_file()] == []

    @pytest.mark.django_db
    def test_a_page_links_no_stylesheet_from_another_host(self, client):
        html = client.get("/").content.decode()
        sheets = STYLESHEET_LINK.findall(html)

        assert any("bootstrap-icons" in link for link in sheets)
        offsite = [
            link for link in sheets if re.search(r'href=["\'](?:https?:)?//', link)
        ]
        assert offsite == []
