"""Tests for ``fairdm/management/commands/generate_fake_data.py``."""

from io import StringIO

import pytest
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import override_settings

from fairdm.contrib.contributors.models import Contribution, Person
from fairdm.core.models import Dataset, Project
from fairdm.factories import DatasetFactory, PersonFactory, ProjectFactory
from fairdm.management.commands.generate_fake_data import Command


@pytest.mark.django_db
class TestAddContributors:
    def test_each_contributor_is_credited_once_with_roles(self):
        project = ProjectFactory()
        people = [PersonFactory(), PersonFactory()]

        Command()._add_contributors(project, people)

        credits = Contribution.objects.filter(object_id=project.pk)
        assert credits.count() == 2
        for credit in credits:
            assert credit.roles.exists()

    def test_the_same_contributor_twice_keeps_one_credit(self):
        project = ProjectFactory()
        person = PersonFactory()

        Command()._add_contributors(project, [person, person])

        credits = Contribution.objects.filter(object_id=project.pk, contributor=person)
        assert credits.count() == 1
        assert credits.get().roles.exists()


@pytest.mark.django_db
class TestEnvironmentGate:
    @override_settings(DJANGO_ENV="production")
    def test_clear_outside_development_refuses_and_deletes_nothing(self):
        person = PersonFactory()
        project = ProjectFactory()

        with pytest.raises(CommandError, match="production"):
            call_command("generate_fake_data", "--clear", "--projects", "0")

        assert Person.objects.filter(pk=person.pk).exists()
        assert Project.objects.filter(pk=project.pk).exists()
        assert Project.objects.count() == 1

    def test_clear_in_development_replaces_existing_people(self):
        existing = PersonFactory()

        call_command(
            "generate_fake_data",
            "--clear",
            "--projects",
            "0",
            "--people",
            "1",
            "--organizations",
            "0",
            stdout=StringIO(),
        )

        assert not Person.objects.filter(pk=existing.pk).exists()
        assert Person.objects.count() == 1

    def test_clear_removes_a_published_dataset(self):
        dataset = DatasetFactory(published=True)

        call_command(
            "generate_fake_data",
            "--clear",
            "--projects",
            "0",
            "--people",
            "0",
            "--organizations",
            "0",
            stdout=StringIO(),
        )

        assert not Dataset.all_objects.filter(pk=dataset.pk).exists()
