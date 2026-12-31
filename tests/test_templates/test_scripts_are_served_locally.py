"""Pages load their scripts from FairDM itself, with no inline handler."""

import re
from pathlib import Path

from django.contrib.staticfiles import finders

import fairdm

INLINE_HANDLER = re.compile(r"\son(?:click|change|submit|load|input|keydown|keyup)\s*=")

OTHER_HOST = re.compile(r"""<(?:script|link)\b[^>]*\s(?:src|href)=["']https?://""")

#: Loads jsTree from a CDN and has no page that extends it.
NOT_YET_LOCAL = {"templates/research_vocabs/base.html"}

LIBRARY_FILES = [
    "libs/htmx/htmx.min.js",
    "libs/echarts/echarts.min.js",
    "libs/maplibre-gl/maplibre-gl.js",
    "libs/maplibre-gl/maplibre-gl.css",
    "js/page-actions.js",
    "libs/bootstrap-icons/bootstrap-icons.min.css",
    "libs/bootstrap-icons/fonts/bootstrap-icons.woff2",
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

        assert set(offenders) == NOT_YET_LOCAL
