"""FairDM's German message catalogue is complete, intact and overridable by a portal."""

import ast
import gettext
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest
from django.conf import settings
from django.test import override_settings
from django.utils import translation

import fairdm

CATALOGUE_DIR = Path(fairdm.__file__).parent / "locale"
PO_FILE = CATALOGUE_DIR / "de" / "LC_MESSAGES" / "django.po"
MO_FILE = PO_FILE.with_suffix(".mo")

# Everything a translation must carry over unchanged: printf and brace
# placeholders, template variables and HTML tags or entities.
PLACEHOLDER = re.compile(
    r"%\([^)]+\)[#0\- +]*\d*(?:\.\d+)?[a-zA-Z]|%[#0\- +]*\d*(?:\.\d+)?[sdif]"
    r"|\{\{.*?\}\}|\{[^{}]*\}|<[^>]+>|&\w+;"
)


@pytest.fixture(scope="module")
def msgfmt():
    """Return the path of ``msgfmt``, installing it on CI and failing when absent."""
    path = shutil.which("msgfmt")
    if path is None and os.environ.get("CI"):
        apt = shutil.which("apt-get")
        if apt:
            subprocess.run(  # noqa: S603 - fixed arguments
                ["sudo", apt, "install", "-y", "gettext"],  # noqa: S607
                check=False,
            )
        path = shutil.which("msgfmt")
    if path is None:
        pytest.fail(
            "msgfmt (the gettext tools) is required to compile message catalogues"
        )
    return path


def compile_catalogue(msgfmt, source: Path, target: Path):
    result = subprocess.run(  # noqa: S603 - msgfmt is resolved with shutil.which
        [msgfmt, "--check-format", "-o", str(target), str(source)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    return target


def load(path: Path) -> dict:
    with path.open("rb") as handle:
        return gettext.GNUTranslations(handle)._catalog


def po_pairs(path: Path):
    """Yield ``(msgid, source, translation)`` for each string and plural form."""
    fields: dict[str, str] = {}
    current = None

    def flush():
        msgid = fields.get("msgid", "")
        if not msgid:
            return
        yield msgid, msgid, fields.get("msgstr", fields.get("msgstr[0]", ""))
        if "msgid_plural" in fields:
            yield msgid, fields["msgid_plural"], fields.get("msgstr[1]", "")

    for line in [*path.read_text(encoding="utf-8").splitlines(), ""]:
        if line.startswith("#"):
            continue
        if not line.strip():
            yield from flush()
            fields, current = {}, None
            continue
        match = re.match(
            r"(msgctxt|msgid_plural|msgid|msgstr\[\d\]|msgstr) (\".*\")$", line
        )
        if match:
            current = match.group(1)
            fields[current] = ast.literal_eval(match.group(2))
        elif current:
            fields[current] += ast.literal_eval(line)


class TestShippedCatalogue:
    def test_compiled_file_is_the_current_source(self, msgfmt, tmp_path):
        compiled = compile_catalogue(msgfmt, PO_FILE, tmp_path / "django.mo")

        assert load(compiled) == load(MO_FILE)

    def test_every_string_is_translated(self):
        catalogue = load(MO_FILE)
        untranslated = [key for key, value in catalogue.items() if key and not value]

        assert untranslated == []

    def test_every_translation_keeps_the_placeholders_of_its_source(self):
        broken = [
            msgid
            for msgid, source, target in po_pairs(PO_FILE)
            if sorted(PLACEHOLDER.findall(source))
            != sorted(PLACEHOLDER.findall(target))
        ]

        assert broken == []

    def test_catalogue_is_german(self):
        header = load(MO_FILE)[""]

        assert "Language: de" in header


class TestChoosingGerman:
    def test_fairdm_text_is_shown_in_german(self):
        with translation.override("de"):
            assert translation.gettext("Projects") == "Projekte"
            assert translation.gettext("Datasets") == "Datensätze"

    def test_english_text_is_unchanged(self):
        with translation.override("en"):
            assert translation.gettext("Projects") == "Projects"


@pytest.mark.django_db
class TestPageInGerman:
    def test_a_visitor_who_chooses_german_reads_fairdms_text_in_it(self, client):
        client.cookies[settings.LANGUAGE_COOKIE_NAME] = "de"

        response = client.get("/datasets/")

        assert response["Content-Language"] == "de"
        assert "Datensätze" in response.content.decode()


class TestPortalOverride:
    def test_a_portals_own_catalogue_wins_over_fairdms(self, msgfmt, tmp_path):
        source = tmp_path / "portal" / "locale" / "de" / "LC_MESSAGES"
        source.mkdir(parents=True)
        (source / "django.po").write_text(
            'msgid ""\nmsgstr ""\n"Content-Type: text/plain; charset=UTF-8\\n"\n'
            '"Language: de\\n"\n\nmsgid "Projects"\nmsgstr "Vorhaben"\n',
            encoding="utf-8",
        )
        compile_catalogue(msgfmt, source / "django.po", source / "django.mo")
        locale_dir = str(tmp_path / "portal" / "locale")

        with (
            override_settings(LOCALE_PATHS=[locale_dir, *settings.LOCALE_PATHS]),
            translation.override("de"),
        ):
            assert translation.gettext("Projects") == "Vorhaben"
            # A string the portal leaves alone keeps FairDM's translation.
            assert translation.gettext("Datasets") == "Datensätze"
