"""Tests for individual `fairdm.core.project` migrations."""

import importlib

import pytest
from django.apps import apps as django_apps
from django.db import migrations

from fairdm.core.choices import ProjectStatus
from fairdm.core.project.models import Project
from fairdm.factories import ProjectFactory


class TestFundingShapeMigrationIsIrreversible:
    # Reversing 0008 would silently drop `amount` and the other DataCite funder fields,
    # so a rollback has to fail loudly.
    @staticmethod
    def _operation():
        module = importlib.import_module(
            "fairdm.core.project.migrations.0008_convert_funding_to_datacite_shape"
        )
        return module.Migration.operations[0]

    def test_operation_declares_no_reverse(self):
        assert self._operation().reversible is False


class TestRemovingTheCollaboratorsStatusMovesProjectsToInProgress:
    @staticmethod
    def migration():
        return importlib.import_module(
            "fairdm.core.project.migrations."
            "0017_remove_searching_for_collaborators_status"
        )

    @pytest.mark.django_db
    def test_a_project_at_the_removed_status_ends_in_progress(self):
        searching = ProjectFactory()
        complete = ProjectFactory(status=ProjectStatus.COMPLETE)
        Project.objects.filter(pk=searching.pk).update(status=4)

        self.migration().move_to_in_progress(django_apps, None)

        searching.refresh_from_db()
        complete.refresh_from_db()
        assert searching.status == ProjectStatus.IN_PROGRESS
        assert complete.status == ProjectStatus.COMPLETE

    def test_reversing_the_move_does_nothing(self):
        run_python = self.migration().Migration.operations[0]

        assert run_python.reverse_code is migrations.RunPython.noop
