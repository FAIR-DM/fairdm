"""Tests for ``fairdm/conf/settings/celery.py``."""

import os

import pytest


class TestCelery:
    @pytest.fixture(autouse=True)
    def no_queue_variables(self, monkeypatch):
        monkeypatch.delenv("CELERY_BROKER_URL", raising=False)
        monkeypatch.delenv("CELERY_RESULT_BACKEND", raising=False)

    def test_broker_and_result_backend_take_their_own_databases_of_redis_url(
        self, isolated_env, settings_module
    ):
        os.environ["DJANGO_ENV"] = "qa"
        os.environ["REDIS_URL"] = "redis://cachehost:6380/3"

        module = settings_module()

        assert module.CELERY_BROKER_URL == "redis://cachehost:6380/1"
        assert module.CELERY_RESULT_BACKEND == "redis://cachehost:6380/2"
        assert module.CACHES["default"]["LOCATION"] == "redis://cachehost:6380/3"

    def test_the_queue_variables_replace_the_derived_urls(
        self, isolated_env, settings_module, monkeypatch
    ):
        os.environ["DJANGO_ENV"] = "qa"
        os.environ["REDIS_URL"] = "redis://cachehost:6380/0"
        monkeypatch.setenv("CELERY_BROKER_URL", "redis://queue:6379/5")
        monkeypatch.setenv("CELERY_RESULT_BACKEND", "redis://results:6379/6")

        module = settings_module()

        assert module.CELERY_BROKER_URL == "redis://queue:6379/5"
        assert module.CELERY_RESULT_BACKEND == "redis://results:6379/6"

    def test_an_unset_redis_url_leaves_the_broker_empty(
        self, isolated_env, settings_module
    ):
        os.environ["DJANGO_ENV"] = "qa"

        module = settings_module()

        assert module.CELERY_BROKER_URL == ""
        assert module.CELERY_RESULT_BACKEND == ""

    def test_timezone_comes_from_django_time_zone(self, isolated_env, settings_module):
        os.environ["DJANGO_ENV"] = "qa"
        os.environ["DJANGO_TIME_ZONE"] = "Europe/Berlin"

        module = settings_module()

        assert module.CELERY_TIMEZONE == "Europe/Berlin"
