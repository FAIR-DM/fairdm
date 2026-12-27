"""Tests for the import template tags."""

import pytest
from django.contrib.auth.models import AnonymousUser
from django.template import Context, Template
from django.test import RequestFactory

from fairdm.contributors.choices import ContributionLevel
from fairdm.factories import ContributionFactory, UserFactory

pytestmark = pytest.mark.django_db


def render(user, dataset):
    """Render the tag for the dataset as the user, then the chooser's id.

    Args:
        user: The viewer.
        dataset: The dataset, or None.

    Returns:
        The chooser's id, or ``none`` when the tag gave None.
    """
    request = RequestFactory().get("/")
    request.user = user
    source = (
        "{% load import_tags %}{% import_chooser dataset as chooser %}"
        "{{ chooser.id|default:'none' }}"
    )
    context = Context({"request": request, "dataset": dataset})
    return Template(source).render(context).strip()


class TestImportChooser:
    def test_a_person_who_may_import_gets_the_dialog_of_both_kinds(self, open_dataset):
        user = UserFactory()
        ContributionFactory(
            content_object=open_dataset, contributor=user, level=ContributionLevel.EDIT
        )

        assert render(user, open_dataset) == "ie-import-all"

    def test_a_person_who_may_not_import_gets_none(self, open_dataset):
        user = UserFactory()
        ContributionFactory(
            content_object=open_dataset, contributor=user, level=ContributionLevel.VIEW
        )

        assert render(user, open_dataset) == "none"

    def test_a_visitor_gets_none(self, open_dataset):
        assert render(AnonymousUser(), open_dataset) == "none"

    def test_no_dataset_gives_none(self):
        assert render(UserFactory(), None) == "none"
