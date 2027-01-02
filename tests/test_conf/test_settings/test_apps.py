"""Tests for ``fairdm/conf/settings/apps.py``."""

import os
import subprocess
import sys
from pathlib import Path

import pytest
from django.utils.translation import gettext_lazy

from tests.keys import BACKUP_PUBLIC_KEY


class TestInstalledApps:
    def test_portal_apps_sit_after_django_and_before_fairdm_and_third_party_apps(
        self, isolated_env, settings_module
    ):
        os.environ["DJANGO_ENV"] = "qa"

        module = settings_module(
            setup_call="fairdm.setup(apps=['a_portal_app'])",
        )

        apps = module.INSTALLED_APPS
        assert (
            apps.index("django.contrib.auth")
            < apps.index("a_portal_app")
            < apps.index("fairdm")
        )
        assert apps.index("a_portal_app") < apps.index("allauth")


class TestMetadataFormatsAppOrder:
    def test_the_shipped_formats_come_ahead_of_a_portals_apps(
        self, isolated_env, settings_module
    ):
        os.environ["DJANGO_ENV"] = "qa"

        module = settings_module(setup_call="fairdm.setup(apps=['a_portal_app'])")

        apps = module.INSTALLED_APPS
        assert apps.index("fairdm.contrib.formats") < apps.index("a_portal_app")


class TestContributorsAppRegistration:
    def test_contributors_app_loads_behind_django_contrib_auth(
        self, isolated_env, settings_module
    ):
        os.environ["DJANGO_ENV"] = "qa"

        module = settings_module()

        contributors_index = module.INSTALLED_APPS.index("fairdm.contributors")
        auth_index = module.INSTALLED_APPS.index("django.contrib.auth")

        assert contributors_index > auth_index


class TestTemplateAndStaticPrecedence:
    @pytest.mark.slow
    def test_portal_template_wins_over_fairdm_template_at_the_same_path(
        self, isolated_env, tmp_path
    ):
        repo_root = Path(__file__).resolve().parents[3]

        # A minimal portal app shadowing a real FairDM template path
        # (fairdm/templates/base.html) with its own file of the same name.
        app_dir = tmp_path / "a_shadowing_portal_app"
        (app_dir / "templates").mkdir(parents=True)
        (app_dir / "__init__.py").write_text("")
        (app_dir / "templates" / "base.html").write_text("PORTAL OVERRIDE\n")

        settings_dir = tmp_path / "config"
        settings_dir.mkdir()
        (settings_dir / "__init__.py").write_text("")
        (settings_dir / "settings.py").write_text(
            "import fairdm\nfairdm.setup(apps=['a_shadowing_portal_app'])\n"
        )

        env = {
            key: value
            for key, value in os.environ.items()
            if not key.startswith(
                (
                    "DJANGO_",
                    "DATABASE_",
                    "REDIS_",
                    "POSTGRES_",
                    "EMAIL_",
                    "S3_",
                    "SENTRY_",
                )
            )
        }
        env |= {
            "DJANGO_ENV": "qa",
            "DJANGO_SETTINGS_MODULE": "config.settings",
            "PYTHONPATH": f"{tmp_path}{os.pathsep}{repo_root}",
            # "qa" ships no override module, so it boots on the production baseline and the guard applies.
            # The guard reads configuration and never connects, so the values only have to be well-formed.
            "DJANGO_SECRET_KEY": "x" * 64,
            "DJANGO_SITE_NAME": "Example Portal",
            "DJANGO_ALLOWED_HOSTS": "portal.example.org",
            "DJANGO_DEBUG": "False",
            "DATABASE_URL": "postgres://portal:portal@localhost:5432/portal",
            "REDIS_URL": "redis://localhost:6379/1",
            "BACKUP_PUBLIC_KEY": BACKUP_PUBLIC_KEY,
            "S3_BUCKET_NAME": "portal-files",
            "EMAIL_HOST": "smtp.example.com",
            "NUM_PROXIES": "1",
        }
        result = subprocess.run(
            [
                sys.executable,
                "-c",
                "import django; django.setup()\n"
                "from django.template import loader\n"
                "print(loader.get_template('base.html').origin.name)",
            ],
            cwd=tmp_path,
            env=env,
            capture_output=True,
            text=True,
            timeout=180,
        )

        assert result.returncode == 0, result.stderr[-3000:]
        assert "a_shadowing_portal_app" in result.stdout


class TestPortalNamespace:
    def test_a_gettext_alias_imported_before_setup_survives_it(
        self, isolated_env, settings_module
    ):
        os.environ["DJANGO_ENV"] = "qa"

        module = settings_module(
            setup_call=(
                "from django.utils.translation import gettext_lazy as _\n\n"
                "fairdm.setup()"
            ),
        )

        assert module._ is gettext_lazy


class TestAdmins:
    def test_no_one_is_emailed_until_an_address_is_given(
        self, isolated_env, settings_module
    ):
        os.environ["DJANGO_ENV"] = "qa"

        module = settings_module()

        assert module.ADMINS == []
        assert module.MANAGERS == []

    def test_the_given_address_is_emailed(self, isolated_env, settings_module):
        os.environ["DJANGO_ENV"] = "qa"
        os.environ["DJANGO_SUPERUSER_EMAIL"] = "operator@example.org"

        module = settings_module()

        assert module.ADMINS == [("Super User", "operator@example.org")]
        assert module.MANAGERS == module.ADMINS
