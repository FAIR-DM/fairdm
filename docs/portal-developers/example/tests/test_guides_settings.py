"""The settings guide's claims hold for the example's settings modules.

Checks ``docs/portal-developers/guides/settings.md`` against ``config/settings.py``
and ``config/production.py``, which run in a process of their own because
``fairdm.setup()`` builds a whole settings module.
"""

import inspect
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

import fairdm

REPO_ROOT = Path(__file__).resolve().parents[4]
PAGE = (Path(__file__).resolve().parents[2] / "guides" / "settings.md").read_text(
    encoding="utf-8"
)

SETTINGS = """
import json
import runpy

settings = runpy.run_path("docs/portal-developers/example/config/settings.py")
apps = settings["INSTALLED_APPS"]
print(json.dumps({
    "sediments_first": apps.index("sediments") < apps.index("fairdm"),
    "vocabulary": str(
        settings["CONTROLLED_VOCABULARIES"]["sediment-texture"]["source"]
    ),
    "theme": settings["MVP_CONFIG"]["theme"],
    "site_name": bool(settings["MVP_CONFIG"].get("site_name")),
    "logger": settings["LOGGING"]["loggers"]["sediments"],
    "fairdm_loggers": len(settings["LOGGING"]["loggers"]) > 1,
    "user_day": settings["REST_FRAMEWORK"]["DEFAULT_THROTTLE_RATES"]["user_day"],
    "languages": [code for code, _ in settings.get("LANGUAGES", [])],
    "parler": [e["code"] for e in settings.get("PARLER_LANGUAGES", {}).get(1, [])],
}))
"""


def example_settings(environment):
    """The values the guide quotes, from the example's settings in one environment."""
    result = subprocess.run(  # noqa: S603 - runs this module's own constant script
        [sys.executable, "-c", SETTINGS],
        cwd=REPO_ROOT,
        # The example schema package is installed for the framework guides.
        env={
            **os.environ,
            "DJANGO_ENV": environment,
            "FAIRDM_DISCOVER_SCHEMAS": "false",
        },
        capture_output=True,
        text=True,
        timeout=180,
    )
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout.splitlines()[-1])


@pytest.fixture(scope="module")
def development():
    return example_settings("development")


@pytest.fixture(scope="module")
def production():
    return example_settings("production")


class TestOneCall:
    """`setup()` takes the portal's apps and no settings."""

    def test_setup_takes_four_arguments_and_no_settings(self):
        parameters = inspect.signature(fairdm.setup).parameters

        assert list(parameters) == ["apps", "addons", "base_dir", "env_file"]
        with pytest.raises(TypeError):
            fairdm.setup(DEBUG=True)

    @pytest.mark.slow
    def test_the_portals_apps_come_before_fairdms(self, development):
        assert development["sediments_first"]


@pytest.mark.slow
class TestChangingASetting:
    """The example changes the entries it names and keeps FairDM's."""

    def test_the_theme_replaces_one_key(self, development):
        assert development["theme"] == {"default": "corporate", "dark": "business"}
        assert development["site_name"]

    def test_the_logger_is_added_beside_fairdms(self, development):
        assert development["logger"] == {"handlers": ["console"], "level": "INFO"}
        assert development["fairdm_loggers"]

    def test_the_vocabulary_and_the_rate_limit(self, development):
        assert development["vocabulary"].endswith("vocabularies/sediment-texture.ttl")
        assert development["user_day"] == "50000/day"


@pytest.mark.slow
class TestASettingForOneEnvironment:
    """Only production finds `config/production.py`, which narrows the languages."""

    def test_production_narrows_the_languages_and_parler_with_them(self, production):
        assert production["languages"] == ["en", "de"]
        assert production["parler"] == ["en", "de"]

    def test_development_keeps_fairdms_languages(self, development):
        assert development["languages"] != ["en", "de"]

    def test_the_page_names_the_codes_it_quotes(self):
        for code in ("`fairdm.E400`", "`DJANGO_ENV=development`", "`production.py`"):
            assert code in PAGE
