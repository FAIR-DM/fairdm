"""Tests for ``fairdm/conf/development.py``."""

import importlib.util
import os
from unittest import mock

import pytest


class TestDevelopmentDefaults:
    def test_development_secret_key_is_clearly_marked_and_not_empty(
        self, isolated_env, settings_module
    ):
        os.environ["DJANGO_ENV"] = "development"

        module = settings_module()

        assert module.SECRET_KEY != ""
        assert "insecure" in module.SECRET_KEY.lower()
        assert "dev" in module.SECRET_KEY.lower()

    def test_development_serves_any_host_and_the_baseline_none(
        self, isolated_env, settings_module
    ):
        os.environ["DJANGO_ENV"] = "qa"
        assert settings_module().ALLOWED_HOSTS == []

        os.environ["DJANGO_ENV"] = "development"
        assert settings_module().ALLOWED_HOSTS == ["*"]

    def test_thumbnail_debug_is_a_development_override_not_a_baseline_default(
        self, isolated_env, settings_module
    ):
        os.environ["DJANGO_ENV"] = "qa"
        assert settings_module().THUMBNAIL_DEBUG is False

        os.environ["DJANGO_ENV"] = "development"
        assert settings_module().THUMBNAIL_DEBUG is True


class TestDevelopmentCookieNames:
    def test_development_pairs_no_prefixed_name_with_an_insecure_cookie(
        self, isolated_env, settings_module
    ):
        os.environ["DJANGO_ENV"] = "development"

        module = settings_module()

        for name_setting, secure_setting in (
            ("CSRF_COOKIE_NAME", "CSRF_COOKIE_SECURE"),
            ("SESSION_COOKIE_NAME", "SESSION_COOKIE_SECURE"),
        ):
            name = getattr(module, name_setting)
            secure = getattr(module, secure_setting)
            assert secure or not name.startswith(("__Secure-", "__Host-")), (
                f"{name_setting}={name!r} is rejected by browsers "
                f"while {secure_setting} is False"
            )

    def test_development_csrf_cookie_is_one_a_browser_will_store(
        self, isolated_env, settings_module
    ):
        from django.http import HttpResponse
        from django.middleware.csrf import CsrfViewMiddleware, get_token
        from django.test import RequestFactory, override_settings

        os.environ["DJANGO_ENV"] = "development"
        module = settings_module()

        def view(request):
            get_token(request)  # what {% csrf_token %} does in the template
            return HttpResponse()

        with override_settings(
            CSRF_COOKIE_NAME=module.CSRF_COOKIE_NAME,
            CSRF_COOKIE_SECURE=module.CSRF_COOKIE_SECURE,
            CSRF_USE_SESSIONS=False,
        ):
            request = RequestFactory().get("/account-center/login/", secure=False)
            response = CsrfViewMiddleware(view)(request)

        cookie = response.cookies[module.CSRF_COOKIE_NAME]

        assert not (
            cookie.key.startswith(("__Secure-", "__Host-")) and not cookie["secure"]
        ), f"browsers discard this header: {cookie.OutputString()}"


LOCMEM = "django.core.cache.backends.locmem.LocMemCache"
LOCAL_STORAGE = "django.core.files.storage.FileSystemStorage"


class TestDevelopmentStorage:
    def test_development_keeps_media_and_backups_on_the_local_disk_with_s3_configured(
        self, isolated_env, settings_module, monkeypatch
    ):
        os.environ["DJANGO_ENV"] = "development"
        os.environ["S3_ACCESS_KEY_ID"] = "access-key"
        os.environ["S3_SECRET_ACCESS_KEY"] = "secret-key"
        os.environ["S3_BUCKET_NAME"] = "my-bucket"
        monkeypatch.setenv("BACKUP_DIR", "/var/lib/fairdm/backups")

        module = settings_module()

        assert module.STORAGES["default"]["BACKEND"] == LOCAL_STORAGE
        assert module.STORAGES["dbbackup"] == {
            "BACKEND": LOCAL_STORAGE,
            "OPTIONS": {"location": "/var/lib/fairdm/backups"},
        }

    def test_backup_dir_defaults_to_a_directory_beside_the_project(
        self, isolated_env, settings_module, monkeypatch
    ):
        os.environ["DJANGO_ENV"] = "development"
        monkeypatch.delenv("BACKUP_DIR", raising=False)

        module = settings_module()

        location = module.STORAGES["dbbackup"]["OPTIONS"]["location"]
        assert location == str(module.BASE_DIR / "backups")


REDIS = "django_redis.cache.RedisCache"


class TestDevelopmentWithoutRedis:
    def test_every_cache_alias_is_in_memory_when_redis_url_is_unset(
        self, isolated_env, settings_module
    ):
        os.environ["DJANGO_ENV"] = "qa"
        baseline_aliases = set(settings_module().CACHES)

        os.environ["DJANGO_ENV"] = "development"
        caches = settings_module().CACHES

        assert set(caches) == baseline_aliases
        assert {config["BACKEND"] for config in caches.values()} == {LOCMEM}

    def test_in_memory_aliases_do_not_share_a_store(
        self, isolated_env, settings_module
    ):
        os.environ["DJANGO_ENV"] = "development"

        caches = settings_module().CACHES

        locations = [config["LOCATION"] for config in caches.values()]
        assert len(set(locations)) == len(locations)

    def test_an_empty_redis_url_counts_as_unset(self, isolated_env, settings_module):
        os.environ["DJANGO_ENV"] = "development"
        os.environ["REDIS_URL"] = ""

        module = settings_module()

        assert module.CACHES["default"]["BACKEND"] == LOCMEM
        assert module.CELERY_TASK_ALWAYS_EAGER is True

    def test_first_sign_in_attempt_is_not_rate_limited(
        self, isolated_env, settings_module
    ):
        from allauth.core import ratelimit
        from django.test import RequestFactory, override_settings

        os.environ["DJANGO_ENV"] = "development"
        module = settings_module()
        request = RequestFactory().post("/account-center/login/")

        with override_settings(CACHES=module.CACHES):
            assert ratelimit.consume(request, action="login", key="someone@example.com")

    def test_a_configured_redis_url_is_used_as_given(
        self, isolated_env, settings_module
    ):
        os.environ["DJANGO_ENV"] = "development"
        os.environ["REDIS_URL"] = "redis://cachehost:6380/2"

        module = settings_module()

        assert {config["BACKEND"] for config in module.CACHES.values()} == {REDIS}
        assert module.CACHES["default"]["LOCATION"] == "redis://cachehost:6380/2"
        assert module.CELERY_BROKER_URL == "redis://cachehost:6380/2"
        assert module.CELERY_TASK_ALWAYS_EAGER is False


PANEL_APPS = ["dj_urls_panel", "dj_signals_panel"]


class TestDevelopmentOnlyPanels:
    @pytest.fixture
    def panel_not_installed(self):
        find_spec = importlib.util.find_spec

        def without_panel(name, *args, **kwargs):
            if name == "dj_signals_panel":
                return None
            return find_spec(name, *args, **kwargs)

        with mock.patch("importlib.util.find_spec", without_panel):
            yield

    @pytest.mark.parametrize("app", PANEL_APPS)
    def test_development_installs_each_panel_before_the_dashboard(
        self, isolated_env, settings_module, app
    ):
        os.environ["DJANGO_ENV"] = "development"

        apps = settings_module().INSTALLED_APPS

        assert app in apps
        assert apps.index(app) < apps.index("dj_control_room")

    @pytest.mark.parametrize("app", PANEL_APPS)
    def test_the_production_baseline_installs_neither_panel(
        self, isolated_env, settings_module, app
    ):
        os.environ["DJANGO_ENV"] = "qa"

        assert app not in settings_module().INSTALLED_APPS

    def test_a_panel_that_is_not_installed_is_left_out_and_the_other_stays(
        self, isolated_env, settings_module, panel_not_installed
    ):
        os.environ["DJANGO_ENV"] = "development"

        apps = settings_module().INSTALLED_APPS

        assert "dj_signals_panel" not in apps
        assert "dj_urls_panel" in apps


class TestBrowserReload:
    @pytest.fixture
    def browser_reload_not_installed(self):
        find_spec = importlib.util.find_spec

        def without_browser_reload(name, *args, **kwargs):
            if name == "django_browser_reload":
                return None
            return find_spec(name, *args, **kwargs)

        with mock.patch("importlib.util.find_spec", without_browser_reload):
            yield

    def test_a_portal_without_the_package_composes_settings_without_it(
        self, isolated_env, settings_module, browser_reload_not_installed
    ):
        os.environ["DJANGO_ENV"] = "development"

        module = settings_module()

        assert "django_browser_reload" not in module.INSTALLED_APPS
        assert not [m for m in module.MIDDLEWARE if "browser_reload" in m]

    def test_a_portal_with_the_package_gets_the_app_and_its_middleware(
        self, isolated_env, settings_module
    ):
        os.environ["DJANGO_ENV"] = "development"

        module = settings_module()

        assert "django_browser_reload" in module.INSTALLED_APPS
        assert (
            "django_browser_reload.middleware.BrowserReloadMiddleware"
            in module.MIDDLEWARE
        )
