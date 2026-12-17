"""Tests for ``fairdm/conf/settings/api.py``."""

import os

import pytest
from django.core.exceptions import ImproperlyConfigured


class TestApi:
    def test_spectacular_title_and_description_are_finalised_within_the_module(
        self, isolated_env, settings_module
    ):
        from fairdm.api.settings import FAIRDM_API_DESCRIPTION, FAIRDM_API_TITLE

        os.environ["DJANGO_ENV"] = "qa"

        module = settings_module()

        assert module.SPECTACULAR_SETTINGS["TITLE"] == FAIRDM_API_TITLE
        assert module.SPECTACULAR_SETTINGS["DESCRIPTION"] == FAIRDM_API_DESCRIPTION

    def test_the_number_of_proxies_comes_from_the_environment(
        self, isolated_env, settings_module
    ):
        os.environ["DJANGO_ENV"] = "qa"
        os.environ["NUM_PROXIES"] = "2"

        module = settings_module()

        assert module.REST_FRAMEWORK["NUM_PROXIES"] == 2

    def test_no_number_of_proxies_is_chosen_when_the_variable_is_unset(
        self, isolated_env, settings_module
    ):
        os.environ["DJANGO_ENV"] = "qa"

        module = settings_module()

        assert "NUM_PROXIES" not in module.REST_FRAMEWORK

    def test_a_number_of_proxies_that_is_not_a_whole_number_stops_the_settings(
        self, isolated_env, settings_module
    ):
        os.environ["DJANGO_ENV"] = "qa"
        os.environ["NUM_PROXIES"] = "one"

        with pytest.raises(ImproperlyConfigured, match="NUM_PROXIES"):
            settings_module()
