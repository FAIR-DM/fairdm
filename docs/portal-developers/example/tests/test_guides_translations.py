"""The translations guide's claims hold for FairDM's catalogue and the example.

Checks ``docs/portal-developers/guides/translations.md`` against
``config/production.py``, FairDM's German catalogue and the ``LOCALE_PATHS`` FairDM
sets.
"""

import gettext
import re
from pathlib import Path

from django.conf import settings

import fairdm

EXAMPLE = Path(__file__).resolve().parents[1]
PAGE = (Path(__file__).resolve().parents[2] / "guides" / "translations.md").read_text(
    encoding="utf-8"
)
LOCALE = Path(fairdm.__file__).resolve().parent / "locale"


class TestOfferingGerman:
    def test_the_production_module_offers_english_and_german(self):
        source = (EXAMPLE / "config" / "production.py").read_text(encoding="utf-8")
        block = source[source.index("LANGUAGES = [") : source.index("PARLER_LANGUAGES")]

        assert re.findall(r'\("(\w+)", _\(', block) == ["en", "de"]

    def test_fairdm_ships_a_compiled_german_catalogue(self):
        assert (LOCALE / "de" / "LC_MESSAGES" / "django.mo").is_file()
        assert "`fairdm/locale/de/`" in PAGE


class TestChangingAString:
    def test_fairdm_translates_projects_as_projekte(self):
        german = gettext.translation("django", localedir=LOCALE, languages=["de"])

        assert german.gettext("Projects") == "Projekte"
        assert '"Projekte"' in PAGE

    def test_the_portals_own_catalogue_is_searched_under_project_locale(self):
        assert Path(settings.LOCALE_PATHS[0]).parts[-2:] == ("project", "locale")
        assert "`project/locale/`" in PAGE
