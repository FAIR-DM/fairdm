"""Tests for fairdm/utils/context_processors.py."""

import copy

import pytest
from django.test import RequestFactory

from fairdm.contrib.identity.models import Identity
from fairdm.utils.context_processors import fairdm


@pytest.mark.django_db
class TestPageConfig:
    def test_the_portal_name_reaches_the_page_and_leaves_the_setting_alone(
        self, settings
    ):
        settings.PAGE_CONFIG = {"brand": {"text": "From the settings"}}
        before = copy.deepcopy(settings.PAGE_CONFIG)
        identity = Identity.get_solo()
        identity.set_current_language("en")
        identity.name = "Heat Flow Portal"
        identity.save()

        context = fairdm(RequestFactory().get("/"))

        assert context["page_config"]["brand"]["text"] == "Heat Flow Portal"
        assert settings.PAGE_CONFIG == before
