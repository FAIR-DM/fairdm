"""Tests for ``record``: attributing settings a portal changes after ``setup()`` (FS-001 US-4)."""

import os
from io import StringIO
from types import SimpleNamespace
from unittest import mock

import pytest
from django.core.management import call_command

from fairdm.conf import record


@pytest.fixture
def show_config(production_env, settings_module):
    """Return ``show(setting, after)``: the ``show_config`` line for one setting.

    The portal's settings module is executed with ``after`` appended to it, and the
    values it ends up with stand in for Django's settings, which hold every uppercase
    name the module defines as explicitly set.
    """
    os.environ["DJANGO_ENV"] = "development"
    original_layers = record.layers()

    def show(setting: str, after: str = "") -> str:
        module = settings_module(after=after)
        values = {name: getattr(module, name) for name in dir(module) if name.isupper()}
        stand_in = SimpleNamespace(
            **values, is_overridden=lambda name: name in values
        )
        out = StringIO()
        with mock.patch("fairdm.management.commands.show_config.settings", stand_in):
            call_command("show_config", setting, stdout=out)
        return out.getvalue()

    yield show

    record.replace(original_layers)


class TestSettingsChangedAfterSetup:
    def test_a_reassigned_setting_is_attributed_to_the_portal_settings_module(
        self, show_config
    ):
        output = show_config("LANGUAGE_CODE", after='LANGUAGE_CODE = "fr"')

        assert "portal settings module" in output

    def test_a_list_extended_in_place_is_attributed_to_the_portal_settings_module(
        self, show_config
    ):
        output = show_config("INSTALLED_APPS", after='INSTALLED_APPS += ["extra"]')

        assert "portal settings module" in output

    def test_a_setting_the_portal_does_not_touch_keeps_its_original_layer(
        self, show_config
    ):
        output = show_config("ROOT_URLCONF", after='LANGUAGE_CODE = "fr"')

        assert "(baseline)" in output

    def test_a_setting_only_the_portal_module_defines_is_attributed_to_it(
        self, show_config
    ):
        output = show_config("CUSTOM_PORTAL_SETTING", after="CUSTOM_PORTAL_SETTING = 1")

        assert "portal settings module" in output

    def test_the_snapshot_never_reaches_the_output(self, show_config):
        output = show_config("LANGUAGE_CODE", after='LANGUAGE_CODE = "fr"')

        assert output.count("\n") == 1

    def test_a_second_setup_replaces_the_snapshot(self, show_config, settings_module):
        show_config("LANGUAGE_CODE", after='LANGUAGE_CODE = "fr"')

        assert record.changed_after_setup("LANGUAGE_CODE", "fr", True) is True
        record.reset()

        assert record.changed_after_setup("LANGUAGE_CODE", "fr", True) is False
