"""Integration tests for fairdm.conf configuration checks."""

import asyncio
import contextlib
import io
import sys
from unittest import mock

import pytest
from django.contrib.auth import get_user_model
from django.core.checks import Error
from django.core.checks import Warning as CheckWarning
from django.core.management import call_command
from django.core.management.base import SystemCheckError
from django.test import override_settings

import fairdm.conf.addons as addons
from fairdm.conf.checks import check_addons_stay_within_contract
from tests.keys import BACKUP_PUBLIC_KEY


class TestDatabaseChecks:
    @override_settings(DATABASES={})
    def test_check_database_configured_missing(self):
        from fairdm.conf.checks import check_database_configured

        errors = check_database_configured(app_configs=None)

        assert len(errors) == 1
        assert isinstance(errors[0], Error)
        assert errors[0].id == "fairdm.E100"
        assert "DATABASES" in errors[0].msg
        assert "DATABASE_URL" in errors[0].hint

    @override_settings(DATABASES={"default": {}})
    def test_check_database_configured_empty(self):
        from fairdm.conf.checks import check_database_configured

        errors = check_database_configured(app_configs=None)

        assert len(errors) == 1
        assert isinstance(errors[0], Error)

    @override_settings(
        DATABASES={
            "default": {"ENGINE": "django.db.backends.postgresql", "NAME": "test"}
        }
    )
    def test_check_database_configured_valid(self):
        from fairdm.conf.checks import check_database_configured

        errors = check_database_configured(app_configs=None)

        assert errors == []

    @override_settings(
        DATABASES={
            "default": {"ENGINE": "django.db.backends.sqlite3", "NAME": "db.sqlite3"}
        }
    )
    def test_check_database_production_ready_sqlite(self):
        from fairdm.conf.checks import check_database_production_ready

        errors = check_database_production_ready(app_configs=None)

        assert len(errors) == 1
        assert isinstance(errors[0], Error)
        assert errors[0].id == "fairdm.E101"

    @override_settings(
        DATABASES={
            "default": {"ENGINE": "django.db.backends.postgresql", "NAME": "test"}
        }
    )
    def test_check_database_production_ready_postgresql_without_postgis(self):
        from fairdm.conf.checks import check_database_production_ready

        errors = check_database_production_ready(app_configs=None)

        assert [error.id for error in errors] == ["fairdm.E101"]

    @override_settings(
        DATABASES={
            "default": {
                "ENGINE": "django.contrib.gis.db.backends.postgis",
                "NAME": "test",
            }
        }
    )
    def test_check_database_production_ready_postgis(self):
        from fairdm.conf.checks import check_database_production_ready

        errors = check_database_production_ready(app_configs=None)

        assert errors == []


class TestSyntacticallyUnusableValue:
    @override_settings(
        DATABASES={
            "default": {
                "ENGINE": "django.db.backends.postgresql",
                "NAME": "",
                "USER": "",
                "PASSWORD": "",
                "HOST": "",
                "PORT": "",
            }
        }
    )
    def test_malformed_database_url_fails_distinctly_from_absent(self):
        from fairdm.conf.checks import check_database_configured, check_database_usable

        assert check_database_configured(app_configs=None) == []

        errors = check_database_usable(app_configs=None)

        assert len(errors) == 1
        assert isinstance(errors[0], Error)
        assert errors[0].id == "fairdm.E102"


class TestCacheChecks:
    @override_settings(
        CACHES={"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}}
    )
    def test_check_cache_backend_locmem(self):
        from fairdm.conf.checks import check_cache_backend

        errors = check_cache_backend(app_configs=None)

        assert len(errors) == 1
        assert isinstance(errors[0], Error)
        assert errors[0].id == "fairdm.E200"

    @override_settings(
        CACHES={
            "default": {
                "BACKEND": "django_redis.cache.RedisCache",
                "LOCATION": "redis://localhost:6379/1",
            }
        }
    )
    def test_check_cache_backend_redis(self):
        from fairdm.conf.checks import check_cache_backend

        errors = check_cache_backend(app_configs=None)

        assert errors == []

    @override_settings(CACHES={})
    def test_check_cache_backend_caches_absent(self):
        from fairdm.conf.checks import check_cache_backend

        errors = check_cache_backend(app_configs=None)

        assert len(errors) == 1
        assert isinstance(errors[0], Error)
        assert errors[0].id == "fairdm.E200"

    @override_settings(CACHES={"default": {}})
    def test_check_cache_backend_default_empty(self):
        from fairdm.conf.checks import check_cache_backend

        errors = check_cache_backend(app_configs=None)

        assert len(errors) == 1
        assert isinstance(errors[0], Error)
        assert errors[0].id == "fairdm.E200"

    @override_settings(
        CACHES={
            "default": {
                "BACKEND": "django.core.cache.backends.filebased.FileBasedCache",
                "LOCATION": "/tmp/cache",
            }
        }
    )
    def test_check_cache_backend_filebased_is_not_shared(self):
        from fairdm.conf.checks import check_cache_backend

        errors = check_cache_backend(app_configs=None)

        assert len(errors) == 1
        assert isinstance(errors[0], Error)
        assert errors[0].id == "fairdm.E200"

    def test_check_cache_backend_unconfigured_placeholder_fails(self):
        from fairdm.conf.checks import UNCONFIGURED_REDIS_LOCATION, check_cache_backend

        with override_settings(
            CACHES={
                "default": {
                    "BACKEND": "django_redis.cache.RedisCache",
                    "LOCATION": UNCONFIGURED_REDIS_LOCATION,
                }
            }
        ):
            errors = check_cache_backend(app_configs=None)

        assert len(errors) == 1
        assert isinstance(errors[0], Error)
        assert errors[0].id == "fairdm.E200"


class TestSecretKeyChecks:
    @override_settings(SECRET_KEY="")
    def test_check_secret_key_exists_empty(self):
        from fairdm.conf.checks import check_secret_key_exists

        errors = check_secret_key_exists(app_configs=None)

        assert len(errors) == 1
        assert isinstance(errors[0], Error)
        assert errors[0].id == "fairdm.E001"
        assert "SECRET_KEY" in errors[0].msg

    @override_settings(SECRET_KEY="a" * 50)
    def test_check_secret_key_exists_valid(self):
        from fairdm.conf.checks import check_secret_key_exists

        errors = check_secret_key_exists(app_configs=None)

        assert errors == []

    @override_settings(SECRET_KEY="django-insecure-" + "a" * 50)
    def test_check_secret_key_exists_insecure_prefix(self):
        from fairdm.conf.checks import check_secret_key_exists

        errors = check_secret_key_exists(app_configs=None)

        assert len(errors) == 1
        assert isinstance(errors[0], Error)
        assert errors[0].id == "fairdm.E001"

    @override_settings(SECRET_KEY="short-key")
    def test_check_secret_key_exists_too_short(self):
        # Django reports the same condition as security.W009, a warning, which cannot block a boot.
        from fairdm.conf.checks import check_secret_key_exists

        errors = check_secret_key_exists(app_configs=None)

        assert len(errors) == 1
        assert isinstance(errors[0], Error)
        assert errors[0].id == "fairdm.E001"


class TestAllowedHostsChecks:
    @override_settings(ALLOWED_HOSTS=[])
    def test_check_allowed_hosts_configured_empty(self):
        from fairdm.conf.checks import check_allowed_hosts_configured

        errors = check_allowed_hosts_configured(app_configs=None)

        assert len(errors) == 1
        assert isinstance(errors[0], Error)
        assert errors[0].id == "fairdm.E003"
        assert "ALLOWED_HOSTS" in errors[0].msg
        assert "DJANGO_ALLOWED_HOSTS" in errors[0].hint

    @override_settings(ALLOWED_HOSTS=["example.com"])
    def test_check_allowed_hosts_configured_valid(self):
        from fairdm.conf.checks import check_allowed_hosts_configured

        errors = check_allowed_hosts_configured(app_configs=None)

        assert errors == []

    @override_settings(ALLOWED_HOSTS=["*"])
    def test_check_allowed_hosts_secure_wildcard(self):
        from fairdm.conf.checks import check_allowed_hosts_secure

        errors = check_allowed_hosts_secure(app_configs=None)

        assert len(errors) == 1
        assert isinstance(errors[0], Error)
        assert errors[0].id == "fairdm.E004"

    @override_settings(ALLOWED_HOSTS=["example.com", "www.example.com"])
    def test_check_allowed_hosts_secure_valid(self):
        from fairdm.conf.checks import check_allowed_hosts_secure

        errors = check_allowed_hosts_secure(app_configs=None)

        assert errors == []


class TestDebugChecks:
    @override_settings(DEBUG=True)
    def test_check_debug_false_enabled(self):
        from fairdm.conf.checks import check_debug_false

        errors = check_debug_false(app_configs=None)

        assert len(errors) == 1
        assert isinstance(errors[0], Error)
        assert errors[0].id == "fairdm.E005"
        assert "DEBUG" in errors[0].msg

    @override_settings(DEBUG=False)
    def test_check_debug_false_disabled(self):
        from fairdm.conf.checks import check_debug_false

        errors = check_debug_false(app_configs=None)

        assert errors == []


class TestSecureCookiePrefixChecks:
    @override_settings(CSRF_COOKIE_NAME="__Secure-csrftoken", CSRF_COOKIE_SECURE=False)
    def test_check_reports_a_prefixed_name_on_an_insecure_cookie(self):
        from fairdm.conf.checks import check_secure_cookie_prefixes_match_secure_flag

        errors = check_secure_cookie_prefixes_match_secure_flag(app_configs=None)

        assert len(errors) == 1
        assert isinstance(errors[0], Error)
        assert errors[0].id == "fairdm.E006"
        assert "CSRF_COOKIE_NAME" in errors[0].msg
        assert "__Secure-" in errors[0].msg

    @override_settings(CSRF_COOKIE_NAME="__Secure-csrftoken", CSRF_COOKIE_SECURE=True)
    def test_check_passes_when_the_prefixed_cookie_is_secure(self):
        from fairdm.conf.checks import check_secure_cookie_prefixes_match_secure_flag

        assert check_secure_cookie_prefixes_match_secure_flag(app_configs=None) == []

    @override_settings(CSRF_COOKIE_NAME="csrftoken", CSRF_COOKIE_SECURE=False)
    def test_check_passes_when_an_insecure_cookie_is_unprefixed(self):
        from fairdm.conf.checks import check_secure_cookie_prefixes_match_secure_flag

        assert check_secure_cookie_prefixes_match_secure_flag(app_configs=None) == []

    @override_settings(
        SESSION_COOKIE_NAME="__Host-sessionid", SESSION_COOKIE_SECURE=False
    )
    def test_check_covers_the_host_prefix_and_the_session_cookie(self):
        from fairdm.conf.checks import check_secure_cookie_prefixes_match_secure_flag

        errors = check_secure_cookie_prefixes_match_secure_flag(app_configs=None)

        assert [error.id for error in errors] == ["fairdm.E006"]
        assert "SESSION_COOKIE_NAME" in errors[0].msg
        assert "__Host-" in errors[0].msg

    @override_settings(
        CSRF_COOKIE_NAME="__Secure-csrftoken",
        CSRF_COOKIE_SECURE=False,
        SESSION_COOKIE_NAME="__Secure-sessionid",
        SESSION_COOKIE_SECURE=False,
    )
    def test_check_reports_every_mismatched_cookie_not_just_the_first(self):
        from fairdm.conf.checks import check_secure_cookie_prefixes_match_secure_flag

        errors = check_secure_cookie_prefixes_match_secure_flag(app_configs=None)

        assert len(errors) == 2
        reported = " ".join(error.msg for error in errors)
        assert "CSRF_COOKIE_NAME" in reported
        assert "SESSION_COOKIE_NAME" in reported

    @override_settings(CSRF_COOKIE_NAME="__Secure-csrftoken", CSRF_COOKIE_SECURE=False)
    def test_check_runs_without_the_deploy_flag(self):
        # The fault only occurs off production, so a check the plain command skipped would never fire where it matters.
        with pytest.raises(SystemCheckError) as excinfo:
            call_command("check", "--tag", "security", "--fail-level", "ERROR")

        assert "fairdm.E006" in str(excinfo.value)


class TestCeleryChecks:
    @override_settings(CELERY_BROKER_URL="")
    def test_check_celery_broker_missing(self):
        from fairdm.conf.checks import check_celery_broker

        errors = check_celery_broker(app_configs=None)

        assert len(errors) == 1
        assert isinstance(errors[0], Error)
        assert errors[0].id == "fairdm.E300"
        assert "CELERY_BROKER_URL" in errors[0].msg

    @override_settings(CELERY_BROKER_URL="redis://localhost:6379/0")
    def test_check_celery_broker_configured(self):
        from fairdm.conf.checks import check_celery_broker

        errors = check_celery_broker(app_configs=None)

        assert errors == []

    @override_settings(CELERY_TASK_ALWAYS_EAGER=True)
    def test_check_celery_async_eager(self):
        from fairdm.conf.checks import check_celery_async

        errors = check_celery_async(app_configs=None)

        assert len(errors) == 1
        assert isinstance(errors[0], Error)
        assert errors[0].id == "fairdm.E301"
        assert "CELERY_TASK_ALWAYS_EAGER" in errors[0].msg

    @override_settings(CELERY_TASK_ALWAYS_EAGER=False)
    def test_check_celery_async_async(self):
        from fairdm.conf.checks import check_celery_async

        errors = check_celery_async(app_configs=None)

        assert errors == []


class TestParlerLanguagesChecks:
    @override_settings(
        LANGUAGES=[("en", "English"), ("de", "German")],
        PARLER_LANGUAGES={
            1: ({"code": "en"}, {"code": "fr"}, {"code": "de"}),
            "default": {"fallback": "en", "hide_untranslated": False},
        },
    )
    # parler enforces the same rule at import time, before any check runs. See
    # tests/test_apps.py::TestParlerLanguagesCheck for where FairDMConfig applies it.
    def test_check_names_the_code_missing_from_languages(self):
        from fairdm.conf.checks import check_parler_languages_subset_of_languages

        errors = check_parler_languages_subset_of_languages(app_configs=None)

        assert len(errors) == 1
        assert isinstance(errors[0], Error)
        assert errors[0].id == "fairdm.E400"
        assert "PARLER_LANGUAGES" in errors[0].msg
        assert "LANGUAGES" in errors[0].msg
        assert "fr" in errors[0].msg

    @override_settings(
        LANGUAGES=[("en", "English")],
        PARLER_LANGUAGES={
            1: ({"code": "en"}, {"code": "fr"}, {"code": "de"}),
            "default": {"fallback": "en", "hide_untranslated": False},
        },
    )
    def test_check_names_every_missing_code_not_just_the_first(self):
        from fairdm.conf.checks import check_parler_languages_subset_of_languages

        errors = check_parler_languages_subset_of_languages(app_configs=None)

        assert len(errors) == 1
        assert "fr" in errors[0].msg
        assert "de" in errors[0].msg

    @override_settings(
        LANGUAGES=[("en", "English"), ("de", "German")],
        PARLER_LANGUAGES={
            1: ({"code": "en"}, {"code": "de"}),
            "default": {"fallback": "en", "hide_untranslated": False},
        },
    )
    def test_check_passes_when_every_parler_code_is_in_languages(self):
        from fairdm.conf.checks import check_parler_languages_subset_of_languages

        errors = check_parler_languages_subset_of_languages(app_configs=None)

        assert errors == []

    @override_settings(
        LANGUAGES=[("fr", "French")],
        PARLER_DEFAULT_LANGUAGE_CODE="fr",
        PARLER_LANGUAGES={
            1: ({"code": "fr-ca"},),
            "default": {"fallback": "fr", "hide_untranslated": False},
        },
    )
    def test_base_subtag_match_is_accepted_like_django_parler_accepts_it(self):
        from fairdm.conf.checks import check_parler_languages_subset_of_languages

        errors = check_parler_languages_subset_of_languages(app_configs=None)

        assert errors == []

    @override_settings(
        LANGUAGES=[("de", "German")],
        PARLER_DEFAULT_LANGUAGE_CODE="en",
        PARLER_LANGUAGES={
            1: ({"code": "de"},),
            "default": {"fallback": "de", "hide_untranslated": False},
        },
    )
    def test_check_names_a_default_language_code_missing_from_languages(self):
        # The "default" entry has no code of its own, so parler falls back to PARLER_DEFAULT_LANGUAGE_CODE
        # and rejects the whole setting on it.
        from fairdm.conf.checks import check_parler_languages_subset_of_languages

        errors = check_parler_languages_subset_of_languages(app_configs=None)

        assert len(errors) == 1
        assert errors[0].id == "fairdm.E400"
        assert "en" in errors[0].msg
        assert "PARLER_DEFAULT_LANGUAGE_CODE" in errors[0].hint

    @override_settings(
        LANGUAGES=[("de", "German")],
        PARLER_DEFAULT_LANGUAGE_CODE="en",
        PARLER_LANGUAGES={
            1: ({"code": "de"},),
            "default": {"code": "de", "fallback": "de", "hide_untranslated": False},
        },
    )
    def test_an_explicit_default_code_wins_over_parler_default_language_code(self):
        from fairdm.conf.checks import check_parler_languages_subset_of_languages

        assert check_parler_languages_subset_of_languages(app_configs=None) == []


# A browser test earlier on the worker leaves its event loop running in the thread,
# and Django refuses a query under a running loop once DJANGO_ALLOW_ASYNC_UNSAFE is
# unset. The loop is put back after the test.
@pytest.fixture
def no_running_loop():
    loop = asyncio.events._get_running_loop()
    asyncio.events._set_running_loop(None)
    try:
        yield
    finally:
        asyncio.events._set_running_loop(loop)


# The full check run includes the vocabulary checks, which read the database.
@pytest.mark.slow
@pytest.mark.django_db
class TestCheckCommandIntegration:
    @override_settings(SECRET_KEY="")
    def test_check_deploy_fails_with_errors(self):
        with pytest.raises(SystemCheckError) as exc_info:
            call_command("check", deploy=True)

        assert "fairdm.E001" in str(exc_info.value)

    @override_settings(
        SECRET_KEY="a" * 50,
        DATABASES={
            "default": {
                "ENGINE": "django.contrib.gis.db.backends.postgis",
                "NAME": "test",
            }
        },
        CACHES={
            "default": {
                "BACKEND": "django_redis.cache.RedisCache",
                "LOCATION": "redis://localhost:6379/1",
            }
        },
        ALLOWED_HOSTS=["example.com"],
        DEBUG=False,
        SESSION_COOKIE_SECURE=True,
        CSRF_COOKIE_SECURE=True,
        CELERY_BROKER_URL="redis://localhost:6379/0",
        CELERY_TASK_ALWAYS_EAGER=False,
        BACKUP_PUBLIC_KEY=BACKUP_PUBLIC_KEY,
        ACCOUNT_EMAIL_VERIFICATION="mandatory",
        EMAIL_BACKEND="django.core.mail.backends.smtp.EmailBackend",
        EMAIL_HOST="smtp.example.com",
    )
    def test_check_deploy_passes_with_valid_config(self, monkeypatch, no_running_loop):
        # The test run sets DJANGO_ALLOW_ASYNC_UNSAFE for the browser tests, and
        # Django's deploy check rejects it, as it should for a deployment.
        monkeypatch.delenv("DJANGO_ALLOW_ASYNC_UNSAFE", raising=False)
        from django.conf import settings

        with override_settings(
            REST_FRAMEWORK={**settings.REST_FRAMEWORK, "NUM_PROXIES": 1},
            SITE_NAME="Test Portal",
        ):
            call_command("check", deploy=True)


# The full check run includes the vocabulary checks, which read the database.
@pytest.mark.django_db
class TestDeployCommand:
    @pytest.mark.parametrize("resolved_environment", ["production", "development"])
    @override_settings(SECRET_KEY="")
    def test_deploy_check_reports_the_same_failure_regardless_of_django_env(
        self, resolved_environment, settings
    ):
        settings.DJANGO_ENV = resolved_environment

        with pytest.raises(SystemCheckError) as exc_info:
            call_command("check", deploy=True)

        assert "fairdm.E001" in str(exc_info.value)


@pytest.fixture
def unresolvable_engine(monkeypatch):
    """A portal with no DATABASE_URL: its first query raises ImproperlyConfigured."""
    from django.db import connections

    original = connections["default"]
    monkeypatch.setitem(
        connections.settings,
        "default",
        {**connections.settings["default"], "ENGINE": "django.db.backends.dummy"},
    )
    del connections._connections.default
    yield
    connections._connections.default = original


@pytest.fixture
def unreachable_database(monkeypatch):
    """A portal whose database refuses connections: a query raises OperationalError."""
    from django.db import connections

    original = connections["default"]
    default = connections.settings["default"]
    monkeypatch.setitem(
        connections.settings,
        "default",
        {
            **default,
            "HOST": "127.0.0.1",
            "PORT": "1",
            "OPTIONS": {**default.get("OPTIONS", {}), "connect_timeout": 2},
        },
    )
    del connections._connections.default
    yield
    connections._connections.default = original


def _delete_group_by_raw_sql(name: str) -> None:
    """Remove a group row, and its permission associations, without going through
    the ORM (FS-003 research R6) - the ORM guard that FS-003 US-5 installs on ``Group`` refuses this
    the same way it refuses an administrator, so a test that wants "the role does
    not exist yet" has to reach around it, exactly as a shell or a script could."""
    from django.db import connection

    with connection.cursor() as cursor:
        cursor.execute("SELECT id FROM auth_group WHERE name = %s", [name])
        row = cursor.fetchone()
        if row is None:
            return
        cursor.execute(
            "DELETE FROM auth_group_permissions WHERE group_id = %s", [row[0]]
        )
        cursor.execute("DELETE FROM auth_group WHERE id = %s", [row[0]])


class TestPortalRolesPresent:
    def test_two_missing_roles_are_named_in_one_error(self, db):
        from fairdm.conf.checks import check_portal_roles_present
        from fairdm.portal_roles import PortalRoles

        PortalRoles.reconcile()
        _delete_group_by_raw_sql(PortalRoles.DATA_CURATOR.name)
        _delete_group_by_raw_sql(PortalRoles.COMMUNITY_MANAGER.name)

        errors = check_portal_roles_present(app_configs=None)

        assert len(errors) == 1
        assert isinstance(errors[0], Error)
        assert errors[0].id == "fairdm.E500"
        assert PortalRoles.DATA_CURATOR.name in errors[0].msg
        assert PortalRoles.COMMUNITY_MANAGER.name in errors[0].msg

    def test_all_four_present_returns_nothing(self, db):
        from fairdm.conf.checks import check_portal_roles_present
        from fairdm.portal_roles import PortalRoles

        PortalRoles.reconcile()

        assert check_portal_roles_present(app_configs=None) == []

    def test_a_missing_group_table_returns_nothing(self, db):
        from django.db import connection

        from fairdm.conf.checks import check_portal_roles_present
        from fairdm.portal_roles import PortalRoles

        # A role is missing, so a readable table would report it.
        PortalRoles.reconcile()
        _delete_group_by_raw_sql(PortalRoles.DATA_CURATOR.name)
        with connection.cursor() as cursor:
            cursor.execute("ALTER TABLE auth_group RENAME TO auth_group_hidden")

        assert check_portal_roles_present(app_configs=None) == []

    def test_a_harness_that_refuses_database_access_returns_nothing(self):
        # No `db` fixture, so pytest-django raises on the first query.
        from fairdm.conf.checks import check_portal_roles_present

        assert check_portal_roles_present(app_configs=None) == []

    def test_a_database_with_no_engine_returns_nothing(self, db, unresolvable_engine):
        from fairdm.conf.checks import check_portal_roles_present

        assert check_portal_roles_present(app_configs=None) == []

    def test_a_database_that_cannot_be_reached_returns_nothing(
        self, db, unreachable_database
    ):
        from fairdm.conf.checks import check_portal_roles_present

        assert check_portal_roles_present(app_configs=None) == []

    @pytest.mark.parametrize("command", ["migrate", "upgrade_vocabularies"])
    def test_stands_down_when_the_current_command_runs_before_the_roles_exist(
        self, db, monkeypatch, command
    ):
        from fairdm.conf.checks import check_portal_roles_present
        from fairdm.portal_roles import PortalRoles

        PortalRoles.reconcile()
        _delete_group_by_raw_sql(PortalRoles.DATA_CURATOR.name)
        monkeypatch.setattr(sys, "argv", ["manage.py", command])

        assert check_portal_roles_present(app_configs=None) == []

    def test_does_not_stand_down_for_an_unrelated_command(self, db, monkeypatch):
        from fairdm.conf.checks import check_portal_roles_present
        from fairdm.portal_roles import PortalRoles

        PortalRoles.reconcile()
        _delete_group_by_raw_sql(PortalRoles.DATA_CURATOR.name)
        monkeypatch.setattr(sys, "argv", ["manage.py", "runserver"])

        errors = check_portal_roles_present(app_configs=None)

        assert len(errors) == 1

    def test_check_deploy_reports_a_missing_role_regardless_of_environment(self, db):
        from fairdm.portal_roles import PortalRoles

        PortalRoles.reconcile()
        _delete_group_by_raw_sql(PortalRoles.DATA_CURATOR.name)

        with pytest.raises(SystemCheckError) as exc_info:
            call_command("check", deploy=True)

        assert "fairdm.E500" in str(exc_info.value)
        assert PortalRoles.DATA_CURATOR.name in str(exc_info.value)


class TestDevAccountsAbsent:
    @override_settings(DJANGO_ENV="production")
    def test_one_dev_address_on_a_production_portal_is_named(self, db):
        from fairdm.conf.checks import check_dev_accounts_absent
        from fairdm.management.commands.create_dev_accounts import DEV_ACCOUNTS

        Person = get_user_model()
        account = DEV_ACCOUNTS[0]
        Person.objects.create_user(
            email=account["email"],
            password="whatever",
            first_name=account["first_name"],
            last_name=account["last_name"],
        )

        errors = check_dev_accounts_absent(app_configs=None)

        assert len(errors) == 1
        assert isinstance(errors[0], Error)
        assert errors[0].id == "fairdm.E501"
        assert account["email"] in errors[0].msg

    @override_settings(DJANGO_ENV="production")
    def test_all_five_dev_addresses_on_a_production_portal_are_named_together(self, db):
        from fairdm.conf.checks import check_dev_accounts_absent
        from fairdm.management.commands.create_dev_accounts import DEV_ACCOUNTS

        Person = get_user_model()
        for account in DEV_ACCOUNTS:
            Person.objects.create_user(
                email=account["email"],
                password="whatever",
                first_name=account["first_name"],
                last_name=account["last_name"],
            )

        errors = check_dev_accounts_absent(app_configs=None)

        assert len(errors) == 1
        for account in DEV_ACCOUNTS:
            assert account["email"] in errors[0].msg

    @override_settings(DJANGO_ENV="production")
    def test_no_dev_addresses_on_a_production_portal_reports_nothing(self, db):
        from fairdm.conf.checks import check_dev_accounts_absent

        assert check_dev_accounts_absent(app_configs=None) == []

    def test_a_development_portal_holding_all_five_reports_nothing(self, db):
        from fairdm.conf.checks import check_dev_accounts_absent

        call_command("create_dev_accounts", verbosity=0)

        assert check_dev_accounts_absent(app_configs=None) == []

    @override_settings(DJANGO_ENV="production")
    def test_the_example_profile_and_role_accounts_are_named_too(self, db):
        # The accounts the overview and profile development data sign in through
        # share the dev password.
        from fairdm.conf.checks import check_dev_accounts_absent

        emails = [
            "regular.user@example.com",
            "staff.user@example.com",
            "admin.user@example.com",
            "community-manager.user@example.com",
            "data-curator.user@example.com",
        ]
        for email in emails:
            get_user_model().objects.create_user(email=email, password="whatever")

        errors = check_dev_accounts_absent(app_configs=None)

        assert len(errors) == 1
        assert errors[0].id == "fairdm.E501"
        assert [email for email in emails if email not in errors[0].msg] == []

    @override_settings(DJANGO_ENV="production")
    def test_every_account_the_demo_seed_creates_with_the_password_is_named(self, db):
        from fairdm.conf.checks import check_dev_accounts_absent
        from fairdm.management.commands.create_dev_accounts import SEED_ACCOUNTS

        for account in SEED_ACCOUNTS:
            get_user_model().objects.create_user(email=account[0], password="x")

        errors = check_dev_accounts_absent(app_configs=None)

        assert len(errors) == 1
        assert "regular.user2@example.com" in errors[0].msg

    def test_a_development_portal_holding_the_seed_accounts_reports_nothing(self, db):
        from fairdm.conf.checks import check_dev_accounts_absent

        get_user_model().objects.create_user(
            email="regular.user2@example.com", password="x"
        )

        assert check_dev_accounts_absent(app_configs=None) == []

    @override_settings(DJANGO_ENV="production")
    def test_a_missing_user_table_returns_nothing(self, db):
        from django.db import connection

        from fairdm.conf.checks import check_dev_accounts_absent

        with connection.cursor() as cursor:
            table = get_user_model()._meta.db_table
            cursor.execute(f'ALTER TABLE "{table}" RENAME TO person_hidden')

        assert check_dev_accounts_absent(app_configs=None) == []

    @override_settings(DJANGO_ENV="production")
    def test_a_harness_that_refuses_database_access_returns_nothing(self):
        from fairdm.conf.checks import check_dev_accounts_absent

        assert check_dev_accounts_absent(app_configs=None) == []

    @override_settings(DJANGO_ENV="production")
    def test_a_database_with_no_engine_returns_nothing(self, db, unresolvable_engine):
        from fairdm.conf.checks import check_dev_accounts_absent

        assert check_dev_accounts_absent(app_configs=None) == []

    @override_settings(DJANGO_ENV="production")
    def test_a_database_that_cannot_be_reached_returns_nothing(
        self, db, unreachable_database
    ):
        from fairdm.conf.checks import check_dev_accounts_absent

        assert check_dev_accounts_absent(app_configs=None) == []


class TestApiProxyCountCheck:
    """A production portal must say how many proxies stand in front of it."""

    @staticmethod
    def rest_framework(**extra):
        """Return the portal's REST_FRAMEWORK with its NUM_PROXIES removed, then ``extra``."""
        from django.conf import settings

        values = {
            k: v for k, v in settings.REST_FRAMEWORK.items() if k != "NUM_PROXIES"
        }
        return {**values, **extra}

    def test_a_portal_without_num_proxies_is_refused(self):
        from fairdm.conf.checks import check_api_proxy_count

        with override_settings(REST_FRAMEWORK=self.rest_framework()):
            found = check_api_proxy_count(app_configs=None)

        assert [(type(item), item.id) for item in found] == [(Error, "fairdm.E601")]

    @pytest.mark.parametrize("proxies", [None, -1, "1", True])
    def test_a_value_that_is_not_a_count_is_refused(self, proxies):
        # None is Django REST framework's own default, which reads the whole header.
        from fairdm.conf.checks import check_api_proxy_count

        with override_settings(REST_FRAMEWORK=self.rest_framework(NUM_PROXIES=proxies)):
            found = check_api_proxy_count(app_configs=None)

        assert [item.id for item in found] == ["fairdm.E601"]

    @pytest.mark.parametrize("proxies", [0, 1, 3])
    def test_a_count_passes(self, proxies):
        from fairdm.conf.checks import check_api_proxy_count

        with override_settings(REST_FRAMEWORK=self.rest_framework(NUM_PROXIES=proxies)):
            assert check_api_proxy_count(app_configs=None) == []

    def test_the_check_stops_a_production_boot(self):
        from django.core.checks.registry import registry

        from fairdm.conf.checks import DeployTags

        with override_settings(REST_FRAMEWORK=self.rest_framework()):
            found = registry.run_checks(
                tags=[DeployTags.production_critical], include_deployment_checks=True
            )

        assert "fairdm.E601" in [message.id for message in found]


class TestControlRoomAccessCheck:
    @pytest.fixture
    def every_panel_installed(self):
        from django.apps import apps

        with mock.patch.object(apps, "is_installed", return_value=True):
            yield

    def test_the_shipped_settings_pass(self, every_panel_installed):
        from fairdm.conf.checks import check_control_room_access

        assert check_control_room_access(app_configs=None) == []

    def test_a_replaced_dictionary_that_drops_the_rule_is_an_error(
        self, settings, every_panel_installed
    ):
        from fairdm.conf.checks import CONTROL_ROOM_SETTINGS, check_control_room_access

        for name in CONTROL_ROOM_SETTINGS:
            setattr(settings, name, {"ENABLE_TESTING": False})

        found = check_control_room_access(app_configs=None)

        assert {item.id for item in found} == {"fairdm.E802"}
        assert all(isinstance(item, Error) for item in found)
        assert len(found) == len(CONTROL_ROOM_SETTINGS)
        for name in CONTROL_ROOM_SETTINGS:
            assert any(name in item.msg for item in found)

    def test_a_group_name_given_as_a_string_does_not_open_a_panel(
        self, settings, every_panel_installed
    ):
        # The package ignores a string, so every staff account would still get in.
        from fairdm.conf.checks import check_control_room_access

        settings.DJ_CACHE_PANEL_SETTINGS = {"ALLOWED_GROUPS": "Portal Administrator"}

        assert [item.id for item in check_control_room_access(app_configs=None)] == [
            "fairdm.E802"
        ]

    @pytest.mark.parametrize("value", [["Portal Staff"], ("Portal Staff",)])
    def test_a_list_or_tuple_of_groups_passes(
        self, settings, every_panel_installed, value
    ):
        from fairdm.conf.checks import check_control_room_access

        settings.DJ_CACHE_PANEL_SETTINGS = {"ALLOWED_GROUPS": value}

        assert check_control_room_access(app_configs=None) == []

    @pytest.mark.parametrize("value", [["a"], "a", ("a",), 3])
    def test_a_setting_that_is_not_a_dictionary_is_reported_not_raised(
        self, settings, every_panel_installed, value
    ):
        from fairdm.conf.checks import check_control_room_access

        settings.DJ_CACHE_PANEL_SETTINGS = value

        assert [item.id for item in check_control_room_access(app_configs=None)] == [
            "fairdm.E802"
        ]

    def test_a_removed_dictionary_is_an_error(self, settings, every_panel_installed):
        from fairdm.conf.checks import check_control_room_access

        del settings.DJ_CACHE_PANEL_SETTINGS

        found = check_control_room_access(app_configs=None)

        assert [item.id for item in found] == ["fairdm.E802"]

    def test_a_panel_opened_to_a_group_passes(self, settings, every_panel_installed):
        from fairdm.conf.checks import check_control_room_access

        settings.DJ_CACHE_PANEL_SETTINGS = {"ALLOWED_GROUPS": ["Portal Administrator"]}

        assert check_control_room_access(app_configs=None) == []

    def test_an_empty_group_list_does_not_open_a_panel(
        self, settings, every_panel_installed
    ):
        from fairdm.conf.checks import check_control_room_access

        settings.DJ_CACHE_PANEL_SETTINGS = {
            "REQUIRE_SUPERUSER": False,
            "ALLOWED_GROUPS": [],
        }

        assert [item.id for item in check_control_room_access(app_configs=None)] == [
            "fairdm.E802"
        ]

    def test_a_panel_that_is_not_installed_is_not_checked(self, settings):
        from django.apps import apps

        from fairdm.conf.checks import check_control_room_access

        settings.DJ_REDIS_PANEL_SETTINGS = {}

        with mock.patch.object(
            apps, "is_installed", side_effect=lambda name: name != "dj_redis_panel"
        ):
            assert check_control_room_access(app_configs=None) == []

    def test_the_check_stops_a_production_boot(self, settings, every_panel_installed):
        from django.core.checks.registry import registry

        from fairdm.conf.checks import DeployTags

        settings.DJ_CACHE_PANEL_SETTINGS = {}

        found = registry.run_checks(
            tags=[DeployTags.production_critical], include_deployment_checks=True
        )

        assert "fairdm.E802" in [message.id for message in found]


class TestEmailVerificationCheck:
    @pytest.mark.parametrize("value", ["none", "optional"])
    def test_verification_other_than_mandatory_is_an_error(self, value):
        from fairdm.conf.checks import check_email_verification_mandatory

        with override_settings(ACCOUNT_EMAIL_VERIFICATION=value):
            found = check_email_verification_mandatory(app_configs=None)

        assert [(type(item), item.id) for item in found] == [(Error, "fairdm.E800")]
        assert repr(value) in found[0].msg

    def test_mandatory_verification_passes(self):
        from fairdm.conf.checks import check_email_verification_mandatory

        with override_settings(ACCOUNT_EMAIL_VERIFICATION="mandatory"):
            assert check_email_verification_mandatory(app_configs=None) == []


class TestEmailBackendCheck:
    SMTP = "django.core.mail.backends.smtp.EmailBackend"

    def test_smtp_without_a_host_is_an_error(self):
        from fairdm.conf.checks import check_email_backend_configured

        with override_settings(EMAIL_BACKEND=self.SMTP, EMAIL_HOST=""):
            found = check_email_backend_configured(app_configs=None)

        assert [(type(item), item.id) for item in found] == [(Error, "fairdm.E801")]
        assert "EMAIL_HOST" in found[0].msg

    @pytest.mark.parametrize("kind", ["console", "dummy", "filebased", "locmem"])
    def test_a_backend_that_delivers_nothing_is_an_error(self, kind):
        from fairdm.conf.checks import check_email_backend_configured

        backend = f"django.core.mail.backends.{kind}.EmailBackend"
        with override_settings(EMAIL_BACKEND=backend, EMAIL_HOST="smtp.example.com"):
            found = check_email_backend_configured(app_configs=None)

        assert [item.id for item in found] == ["fairdm.E801"]
        assert backend in found[0].msg

    def test_smtp_with_a_host_passes(self):
        from fairdm.conf.checks import check_email_backend_configured

        with override_settings(EMAIL_BACKEND=self.SMTP, EMAIL_HOST="smtp.example.com"):
            assert check_email_backend_configured(app_configs=None) == []

    def test_a_third_party_backend_passes_without_a_host(self):
        # Delivery services such as django-anymail send through an API, not SMTP.
        from fairdm.conf.checks import check_email_backend_configured

        with override_settings(
            EMAIL_BACKEND="anymail.backends.mailgun.EmailBackend", EMAIL_HOST=""
        ):
            assert check_email_backend_configured(app_configs=None) == []


class TestProductionGate:
    @override_settings(
        DJANGO_ENV="production",
        ACCOUNT_EMAIL_VERIFICATION="none",
        EMAIL_BACKEND="django.core.mail.backends.smtp.EmailBackend",
        EMAIL_HOST="",
    )
    def test_unverified_sign_up_and_no_mail_server_stop_a_production_boot(self, db):
        from django.core.checks.registry import registry

        from fairdm.conf.checks import DeployTags

        gate = registry.run_checks(
            tags=[DeployTags.production_critical], include_deployment_checks=True
        )

        assert {"fairdm.E800", "fairdm.E801"} <= {message.id for message in gate}

    @override_settings(DJANGO_ENV="production", BACKUP_PUBLIC_KEY="not a key")
    def test_each_of_these_stops_a_web_start(self, db):
        # A missing role, a development account and a backup key that cannot encrypt.
        from django.core.checks.registry import registry

        from fairdm.conf.checks import DeployTags
        from fairdm.management.commands.create_dev_accounts import DEV_ACCOUNTS
        from fairdm.portal_roles import PortalRoles

        PortalRoles.reconcile()
        _delete_group_by_raw_sql(PortalRoles.DATA_CURATOR.name)
        account = DEV_ACCOUNTS[0]
        get_user_model().objects.create_user(
            email=account["email"],
            password="whatever",
            first_name=account["first_name"],
            last_name=account["last_name"],
        )

        found = registry.run_checks(
            tags=[DeployTags.web_start], include_deployment_checks=True
        )

        assert {"fairdm.E500", "fairdm.E501", "fairdm.E701"} <= {
            message.id for message in found
        }

    @override_settings(
        DJANGO_ENV="production",
        BACKUP_PUBLIC_KEY="not a key",
        SILENCED_SYSTEM_CHECKS=["fairdm.E500", "fairdm.E501", "fairdm.E701"],
    )
    def test_silencing_a_web_start_check_does_not_stop_it_stopping_the_start(
        self, db
    ):
        from fairdm.apps import run_serious_checks
        from fairdm.conf.checks import DeployTags
        from fairdm.management.commands.create_dev_accounts import DEV_ACCOUNTS
        from fairdm.portal_roles import PortalRoles

        PortalRoles.reconcile()
        _delete_group_by_raw_sql(PortalRoles.DATA_CURATOR.name)
        account = DEV_ACCOUNTS[0]
        get_user_model().objects.create_user(
            email=account["email"],
            password="whatever",
            first_name=account["first_name"],
            last_name=account["last_name"],
        )

        with pytest.raises(SystemCheckError) as raised:
            run_serious_checks(DeployTags.web_start)

        message = str(raised.value)
        assert all(code in message for code in ("E500", "E501", "E701"))

    @override_settings(DJANGO_ENV="development", BACKUP_PUBLIC_KEY="not a key")
    def test_the_start_checks_pass_in_a_development_environment(self, db):
        from fairdm.apps import run_serious_checks
        from fairdm.conf.checks import DeployTags

        run_serious_checks(DeployTags.web_start)

    def test_the_start_check_command_runs_the_web_start_checks(self):
        with mock.patch("fairdm.apps.run_serious_checks") as run:
            call_command("fairdm_start_checks")

        run.assert_called_once_with("web_start")

    def test_the_checks_that_read_the_database_or_run_gpg_are_not_in_the_boot_gate(
        self,
    ):
        from django.core.checks.registry import registry

        from fairdm.conf.checks import (
            DeployTags,
            check_backup_key_usable,
            check_dev_accounts_absent,
            check_portal_roles_present,
        )

        deployment_checks = registry.get_checks(include_deployment_checks=True)
        gate = [
            check
            for check in deployment_checks
            if DeployTags.production_critical in check.tags
        ]

        for check in (
            check_portal_roles_present,
            check_dev_accounts_absent,
            check_backup_key_usable,
        ):
            assert check not in gate
            assert DeployTags.web_start in check.tags

    @override_settings(DJANGO_ENV="production", BACKUP_PUBLIC_KEY=BACKUP_PUBLIC_KEY)
    def test_the_boot_gate_neither_queries_the_database_nor_runs_gpg(
        self, db, django_assert_num_queries
    ):
        from django.apps import apps

        with (
            mock.patch("fairdm.backups.keys.BackupKey") as backup_key,
            django_assert_num_queries(0),
            # The test settings fail other checks. Only the work done matters.
            contextlib.suppress(SystemCheckError),
        ):
            apps.get_app_config("fairdm")._check_production_configuration()

        backup_key.assert_not_called()


class TestBackupKeyChecks:
    @pytest.fixture(scope="class")
    def key_pair(self, tmp_path_factory):
        from tests.test_backups.conftest import generate_key

        return generate_key(tmp_path_factory.mktemp("gpg"))

    @pytest.fixture(scope="class")
    def sign_only_key(self, tmp_path_factory):
        from tests.test_backups.conftest import generate_key

        return generate_key(tmp_path_factory.mktemp("gpg-sign"), key_usage="sign")

    @pytest.fixture(scope="class")
    def expired_key(self, tmp_path_factory):
        from tests.test_backups.conftest import generate_expired_key

        return generate_expired_key(tmp_path_factory.mktemp("gpg-expired"))

    def test_no_key_reports_e700(self):
        from fairdm.conf.checks import check_backup_key_present

        with override_settings(BACKUP_PUBLIC_KEY=""):
            errors = check_backup_key_present(app_configs=None)

        assert [error.id for error in errors] == ["fairdm.E700"]
        assert "BACKUP_PUBLIC_KEY" in errors[0].msg

    def test_a_key_does_not_report_e700(self, key_pair):
        from fairdm.conf.checks import check_backup_key_present

        with override_settings(BACKUP_PUBLIC_KEY=key_pair.public):
            assert check_backup_key_present(app_configs=None) == []

    def test_a_key_that_is_not_an_armoured_public_key_reports_e701(self):
        from fairdm.conf.checks import check_backup_key_usable

        with override_settings(BACKUP_PUBLIC_KEY="not a key"):
            errors = check_backup_key_usable(app_configs=None)

        assert [error.id for error in errors] == ["fairdm.E701"]

    def test_a_key_that_cannot_encrypt_reports_e701(self, sign_only_key):
        from fairdm.conf.checks import check_backup_key_usable

        with override_settings(BACKUP_PUBLIC_KEY=sign_only_key.public):
            errors = check_backup_key_usable(app_configs=None)

        assert [error.id for error in errors] == ["fairdm.E701"]

    def test_an_expired_key_reports_e701(self, expired_key):
        from fairdm.conf.checks import check_backup_key_usable

        with override_settings(BACKUP_PUBLIC_KEY=expired_key.public):
            errors = check_backup_key_usable(app_configs=None)

        assert [error.id for error in errors] == ["fairdm.E701"]

    def test_a_private_key_reports_e701(self, key_pair):
        from fairdm.conf.checks import check_backup_key_usable

        with override_settings(BACKUP_PUBLIC_KEY=key_pair.private):
            errors = check_backup_key_usable(app_configs=None)

        assert [error.id for error in errors] == ["fairdm.E701"]

    def test_a_usable_key_reports_neither_error(self, key_pair):
        from fairdm.conf.checks import check_backup_key_present, check_backup_key_usable

        with override_settings(BACKUP_PUBLIC_KEY=key_pair.public):
            assert check_backup_key_present(app_configs=None) == []
            assert check_backup_key_usable(app_configs=None) == []

    def test_a_missing_gpg_reports_e701(self, key_pair):
        from fairdm.backups.keys import BackupKey
        from fairdm.conf.checks import check_backup_key_usable

        with (
            override_settings(BACKUP_PUBLIC_KEY=key_pair.public),
            mock.patch.object(
                BackupKey, "fingerprint", new_callable=mock.PropertyMock
            ) as fingerprint,
        ):
            fingerprint.side_effect = OSError("Unable to run gpg")
            errors = check_backup_key_usable(app_configs=None)

        assert [error.id for error in errors] == ["fairdm.E701"]

    def test_an_os_error_reports_its_text_in_e701(self, key_pair):
        from fairdm.backups.keys import BackupKey
        from fairdm.conf.checks import check_backup_key_usable

        with (
            override_settings(BACKUP_PUBLIC_KEY=key_pair.public),
            mock.patch.object(
                BackupKey, "fingerprint", new_callable=mock.PropertyMock
            ) as fingerprint,
        ):
            fingerprint.side_effect = OSError("Read-only file system: '/tmp'")
            errors = check_backup_key_usable(app_configs=None)

        assert "Read-only file system" in errors[0].msg

    def test_no_key_is_not_reported_as_unusable(self):
        from fairdm.conf.checks import check_backup_key_usable

        with override_settings(BACKUP_PUBLIC_KEY=""):
            assert check_backup_key_usable(app_configs=None) == []

    @override_settings(DJANGO_ENV="production", BACKUP_PUBLIC_KEY="", DEBUG=True)
    def test_a_production_boot_with_no_key_refuses_and_names_the_key_with_other_errors(
        self,
    ):
        from django.apps import apps

        with pytest.raises(SystemCheckError) as exc_info:
            apps.get_app_config("fairdm").ready()

        message = str(exc_info.value)
        assert "fairdm.E700" in message
        assert "fairdm.E005" in message

    @override_settings(DJANGO_ENV="development", BACKUP_PUBLIC_KEY="")
    def test_a_development_boot_with_no_key_starts(self):
        from django.apps import apps

        apps.get_app_config("fairdm").ready()


class TestBackupStorageCheck:
    LOCAL = {"BACKEND": "django.core.files.storage.FileSystemStorage"}
    S3 = {"BACKEND": "storages.backends.s3boto3.S3Boto3Storage"}

    @pytest.fixture
    def backup_storage_in(self, settings):
        """Return a function that sets the environment and the backup storage."""

        def configure(environment, storage):
            settings.DJANGO_ENV = environment
            settings.STORAGES = {**settings.STORAGES, "dbbackup": storage}

        return configure

    @pytest.mark.parametrize("environment", ["production", ""])
    def test_local_backups_in_production_report_w700(
        self, backup_storage_in, environment
    ):
        from fairdm.conf.checks import check_backup_storage_is_remote

        backup_storage_in(environment, self.LOCAL)

        messages = check_backup_storage_is_remote(app_configs=None)

        assert [message.id for message in messages] == ["fairdm.W700"]
        assert isinstance(messages[0], CheckWarning)

    def test_s3_backups_in_production_report_nothing(self, backup_storage_in):
        from fairdm.conf.checks import check_backup_storage_is_remote

        backup_storage_in("production", self.S3)

        assert check_backup_storage_is_remote(app_configs=None) == []

    def test_local_backups_in_development_report_nothing(self, backup_storage_in):
        from fairdm.conf.checks import check_backup_storage_is_remote

        backup_storage_in("development", self.LOCAL)

        assert check_backup_storage_is_remote(app_configs=None) == []

    def test_w700_is_listed_by_the_check_command_and_silenceable(
        self, backup_storage_in, settings, db
    ):
        backup_storage_in("production", self.LOCAL)
        shown, silenced = io.StringIO(), io.StringIO()

        call_command("check", stdout=shown, stderr=shown)
        settings.SILENCED_SYSTEM_CHECKS = ["fairdm.W700"]
        call_command("check", stdout=silenced, stderr=silenced)

        assert "fairdm.W700" in shown.getvalue()
        assert "fairdm.W700" not in silenced.getvalue()

    def test_w700_does_not_stop_a_production_boot(self, backup_storage_in):
        from django.core.checks.registry import registry

        from fairdm.conf.checks import DeployTags

        backup_storage_in("production", self.LOCAL)

        gate = registry.run_checks(
            tags=[DeployTags.production_critical], include_deployment_checks=True
        )

        assert "fairdm.W700" not in [message.id for message in gate]


class TestS3BucketCheck:
    S3 = "storages.backends.s3boto3.S3Boto3Storage"
    LOCAL = "django.core.files.storage.FileSystemStorage"

    @pytest.fixture
    def storages_in(self, settings):
        """Return a function that sets the media and backup storages and the bucket."""

        def configure(default, dbbackup, bucket=""):
            settings.AWS_STORAGE_BUCKET_NAME = bucket
            settings.STORAGES = {
                **settings.STORAGES,
                "default": default,
                "dbbackup": dbbackup,
            }

        return configure

    def test_s3_storage_with_no_bucket_reports_e702(self, storages_in):
        from fairdm.conf.checks import check_s3_bucket_named

        storages_in(
            {"BACKEND": self.S3},
            {"BACKEND": self.S3, "OPTIONS": {"bucket_name": "", "location": "backups"}},
        )

        messages = check_s3_bucket_named(app_configs=None)

        assert [message.id for message in messages] == ["fairdm.E702"]
        assert isinstance(messages[0], Error)

    def test_s3_storage_with_the_bucket_named_reports_nothing(self, storages_in):
        from fairdm.conf.checks import check_s3_bucket_named

        storages_in(
            {"BACKEND": self.S3},
            {
                "BACKEND": self.S3,
                "OPTIONS": {"bucket_name": "my-bucket", "location": "backups"},
            },
            bucket="my-bucket",
        )

        assert check_s3_bucket_named(app_configs=None) == []

    def test_an_empty_bucket_option_is_not_filled_from_the_bucket_setting(
        self, storages_in
    ):
        from fairdm.conf.checks import check_s3_bucket_named

        storages_in(
            {"BACKEND": self.LOCAL},
            {"BACKEND": self.S3, "OPTIONS": {"bucket_name": ""}},
            bucket="my-bucket",
        )

        assert [m.id for m in check_s3_bucket_named(app_configs=None)] == [
            "fairdm.E702"
        ]

    def test_storage_off_s3_reports_nothing(self, storages_in):
        from fairdm.conf.checks import check_s3_bucket_named

        storages_in({"BACKEND": self.LOCAL}, {"BACKEND": self.LOCAL})

        assert check_s3_bucket_named(app_configs=None) == []

    @override_settings(
        DJANGO_ENV="production",
        AWS_STORAGE_BUCKET_NAME="",
        STORAGES={
            "default": {"BACKEND": "storages.backends.s3boto3.S3Boto3Storage"},
            "staticfiles": {
                "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"
            },
        },
    )
    def test_a_production_boot_with_no_bucket_refuses_and_names_it(self):
        from django.apps import apps

        with pytest.raises(SystemCheckError) as exc_info:
            apps.get_app_config("fairdm").ready()

        assert "fairdm.E702" in str(exc_info.value)


REFERENCE = "fairdm_example_schema"


class TestAddonContractCheck:
    def test_the_reference_package_passes_the_check(self, monkeypatch):
        monkeypatch.setattr(addons, "loaded_addons", [REFERENCE])

        assert check_addons_stay_within_contract(None) == []

    def test_an_addon_outside_the_contract_is_reported_with_the_module_and_name(
        self, monkeypatch
    ):
        name = "tests.test_conf.breaching_addon"
        monkeypatch.setattr(addons, "loaded_addons", [name])

        found = check_addons_stay_within_contract(None)

        assert [(w.id, w.obj) for w in found] == [("fairdm.W900", name)]
        assert "NON_PRODUCTION_ENVIRONMENTS" in found[0].msg
        assert "fairdm.conf.environment" in found[0].msg


@pytest.mark.django_db
class TestNewPortalCheckOutput:
    """A new portal prints only warnings its developer can act on."""

    def test_check_prints_no_warning_but_the_lookup_contact(self):
        from django.conf import settings
        from django.core.checks import WARNING, run_checks

        loud = [
            m.id
            for m in run_checks()
            if m.level >= WARNING and m.id not in settings.SILENCED_SYSTEM_CHECKS
        ]

        assert loud == ["literature_ui.W001"]


class TestSiteNameSet:
    """A production portal refuses the placeholder name an unset DJANGO_SITE_NAME gives."""

    def test_the_placeholder_name_is_refused(self, settings):
        from fairdm.conf.checks import check_site_name_set

        settings.SITE_NAME = "FairDM Demo"

        assert [error.id for error in check_site_name_set(app_configs=None)] == [
            "fairdm.E007"
        ]

    def test_a_name_of_its_own_passes(self, settings):
        from fairdm.conf.checks import check_site_name_set

        settings.SITE_NAME = "Heat Flow Portal"

        assert check_site_name_set(app_configs=None) == []

