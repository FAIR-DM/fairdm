"""Tests for the view mixins in ``fairdm.views.mixins``."""

import pytest
from django.contrib.auth.models import AnonymousUser
from django.http import Http404
from django.test import RequestFactory

from fairdm.contributors.choices import ContributionLevel
from fairdm.core.dataset.models import Dataset
from fairdm.factories import DatasetFactory, PersonFactory
from fairdm.utils.choices import Visibility
from fairdm.views.mixins import RelatedObjectMixin


class DatasetPage(RelatedObjectMixin):
    base_model = Dataset


def base_object_for(dataset, user):
    view = DatasetPage()
    view.request = RequestFactory().get("/")
    view.request.user = user
    view.kwargs = {"uuid": dataset.uuid}
    return view.base_object


@pytest.mark.django_db
class TestRelatedObjectMixin:
    def test_a_team_member_reaches_their_own_private_dataset(self, grant):
        dataset = DatasetFactory(visibility=Visibility.PRIVATE)
        member = PersonFactory()
        grant(dataset, member, ContributionLevel.MANAGE)
        assert base_object_for(dataset, member) == dataset

    def test_a_visitor_gets_a_404_for_a_private_dataset(self):
        dataset = DatasetFactory(visibility=Visibility.PRIVATE)
        with pytest.raises(Http404):
            base_object_for(dataset, AnonymousUser())

    def test_a_visitor_reaches_a_public_dataset(self):
        dataset = DatasetFactory(visibility=Visibility.PUBLIC)
        assert base_object_for(dataset, AnonymousUser()) == dataset
