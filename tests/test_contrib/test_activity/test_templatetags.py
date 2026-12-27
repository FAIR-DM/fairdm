"""Tests for the activity template tags."""

import pytest
from django.contrib.auth.models import AnonymousUser
from django.template import Context, Template
from django.test import RequestFactory

from fairdm.factories import DatasetFactory
from fairdm.utils.choices import Visibility
from tests.factories import ConcreteSampleFactory

pytestmark = pytest.mark.django_db

TAG = "{% load recent_activity_tags %}{% recent_activity record as activity %}"


def render(record, show):
    """Render the tag for the record as a visitor, then ``show``.

    Args:
        record: The project or dataset.
        show: Template text that prints from the panel kept as ``activity``.

    Returns:
        The rendered text, stripped.
    """
    request = RequestFactory().get("/")
    request.user = AnonymousUser()
    source = TAG + show
    context = Context({"request": request, "record": record})
    return Template(source).render(context).strip()


class TestRecentActivity:
    def test_the_panel_holds_the_lines_the_viewer_may_see(self):
        dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
        ConcreteSampleFactory(dataset=dataset)

        assert render(dataset, "{{ activity.days|length }}") == "1"

    def test_a_record_with_no_lines_beyond_the_panel_has_no_link(self):
        dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=True)

        assert render(dataset, "[{{ activity.more_url }}]") == "[]"
