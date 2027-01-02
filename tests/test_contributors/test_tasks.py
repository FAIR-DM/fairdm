"""Tests for the contributor Celery tasks."""

from datetime import date, timedelta
from email.utils import format_datetime
from unittest.mock import patch

import pytest
import requests
from celery.exceptions import Retry
from django.conf import settings
from django.utils import timezone
from django_celery_beat.models import CrontabSchedule, PeriodicTask

from fairdm.contributors.choices import SyncStatus
from fairdm.contributors.models import ContributorIdentifier, Organization
from fairdm.contributors.receivers import REFRESH_TASK, seed_refresh_task
from fairdm.contributors.services.registries import (
    RegistryRateLimited,
    seconds_to_wait,
)
from fairdm.contributors.tasks import (
    refresh_all_contributors,
    sync_contributor_identifier,
)
from fairdm.core.vocabularies import IDENTIFIER_TYPES

ORCID_ADDRESS = "https://pub.orcid.org/v3.0/0000-0001-2345-6789"
ROR_ADDRESS = "https://api.ror.org/v2/organizations/02nr0ka47"


@pytest.mark.django_db
class TestORCIDSyncTask:
    def test_orcid_sync_task_success(
        self, registry_network, recorded, person, orcid_identifier
    ):
        registry_network.answer(ORCID_ADDRESS, recorded("orcid-record"))
        before = timezone.localdate()

        result = sync_contributor_identifier(orcid_identifier.pk)

        assert result is True
        assert [call.url for call in registry_network.calls] == [ORCID_ADDRESS]
        person.refresh_from_db()
        assert person.synced_data == recorded("orcid-record")
        assert before <= person.last_synced <= timezone.localdate()
        assert person.sync_status == SyncStatus.SUCCEEDED
        assert person.sync_error == ""


@pytest.mark.django_db
class TestRORSyncTask:
    def test_ror_sync_task_success(
        self, registry_network, recorded, organization, ror_identifier
    ):
        registry_network.answer(ROR_ADDRESS, recorded("ror-record"))

        result = sync_contributor_identifier(ror_identifier.pk)

        assert result is True
        assert [call.url for call in registry_network.calls] == [ROR_ADDRESS]
        organization.refresh_from_db()
        assert organization.synced_data == recorded("ror-record")
        assert organization.sync_status == SyncStatus.SUCCEEDED

    def test_ror_sync_task_updates_organization_location(
        self, registry_network, recorded, organization, ror_identifier
    ):
        registry_network.answer(ROR_ADDRESS, recorded("ror-record"))

        sync_contributor_identifier(ror_identifier.pk)

        organization.refresh_from_db()
        assert organization.city == "Potsdam"
        assert organization.country.code == "DE"
        assert organization.location.y == pytest.approx(52.39886)
        assert organization.location.x == pytest.approx(13.06566)

    def test_ror_sync_task_keeps_the_portal_name(
        self, registry_network, recorded, organization, ror_identifier
    ):
        registry_network.answer(ROR_ADDRESS, recorded("ror-record"))

        sync_contributor_identifier(ror_identifier.pk)

        organization.refresh_from_db()
        assert organization.name == "Test University"

    def test_ror_sync_task_names_an_organization_that_has_no_name(
        self, registry_network, recorded, organization, ror_identifier
    ):
        organization.name = ""
        organization.save()
        registry_network.answer(ROR_ADDRESS, recorded("ror-record"))

        sync_contributor_identifier(ror_identifier.pk)

        organization.refresh_from_db()
        assert organization.name == "GFZ Helmholtz Centre for Geosciences"


@pytest.mark.django_db
class TestRORSyncSwitch:
    # FS-005 US-13 scenario 3
    def test_an_organization_that_does_not_follow_ror_is_left_untouched(
        self, registry_network, recorded, organization, ror_identifier
    ):
        organization.city = "Hand Town"
        organization.ror_sync = False
        organization.save()
        registry_network.answer(ROR_ADDRESS, recorded("ror-record"))

        result = sync_contributor_identifier(ror_identifier.pk)

        assert result is False
        organization.refresh_from_db()
        assert organization.city == "Hand Town"
        assert not organization.synced_data
        assert organization.last_synced is None

    def test_the_weekly_refresh_does_not_queue_an_organization_that_does_not_follow_ror(
        self, registry_network, recorded, organization, ror_identifier, orcid_identifier
    ):
        Organization.objects.filter(pk=organization.pk).update(ror_sync=False)
        registry_network.answer(ORCID_ADDRESS, recorded("orcid-record"))

        result = refresh_all_contributors()

        assert result == 1
        assert [call.url for call in registry_network.calls] == [ORCID_ADDRESS]


@pytest.mark.django_db
class TestSyncOutcome:
    def test_a_missing_record_is_recorded_as_a_failure(
        self, registry_network, person, orcid_identifier
    ):
        registry_network.answer(ORCID_ADDRESS, {}, status=404)

        result = sync_contributor_identifier(orcid_identifier.pk)

        assert result is False
        person.refresh_from_db()
        assert person.sync_status == SyncStatus.FAILED
        assert person.sync_error
        assert person.last_synced is None

    def test_a_failure_keeps_the_record_and_date_of_the_last_success(
        self, registry_network, person, orcid_identifier
    ):
        person.record_fetch({"person": {}})
        person.last_synced = date(2026, 1, 5)
        person.save()
        registry_network.answer(ORCID_ADDRESS, {}, status=404)

        sync_contributor_identifier(orcid_identifier.pk)

        person.refresh_from_db()
        assert person.sync_status == SyncStatus.FAILED
        assert person.synced_data == {"person": {}}
        assert person.last_synced == date(2026, 1, 5)

    def test_a_success_clears_the_last_failure(
        self, registry_network, recorded, person, orcid_identifier
    ):
        person.record_failed_fetch("ORCID could not be reached.")
        registry_network.answer(ORCID_ADDRESS, recorded("orcid-record"))

        sync_contributor_identifier(orcid_identifier.pk)

        person.refresh_from_db()
        assert person.sync_status == SyncStatus.SUCCEEDED
        assert person.sync_error == ""

    def test_an_unreadable_answer_is_recorded_as_a_failure(
        self, registry_network, person, orcid_identifier
    ):
        registry_network.answer(ORCID_ADDRESS, ValueError("Invalid JSON"))

        result = sync_contributor_identifier(orcid_identifier.pk)

        assert result is False
        person.refresh_from_db()
        assert person.sync_status == SyncStatus.FAILED

    def test_sync_handles_nonexistent_identifier(self):
        assert sync_contributor_identifier(99999) is False


@pytest.fixture
def retry():
    """Stand in for the task's ``retry``, which raises ``Retry`` as Celery's does."""
    with patch.object(
        sync_contributor_identifier, "retry", side_effect=Retry()
    ) as stub:
        yield stub


@pytest.mark.django_db
class TestSyncRetries:
    def test_a_server_error_is_retried_and_recorded(
        self, registry_network, retry, organization, ror_identifier
    ):
        registry_network.answer(ROR_ADDRESS, {}, status=500)

        with pytest.raises(Retry):
            sync_contributor_identifier(ror_identifier.pk)

        assert isinstance(retry.call_args.kwargs["exc"], requests.HTTPError)
        organization.refresh_from_db()
        assert organization.sync_status == SyncStatus.FAILED

    def test_a_timeout_is_retried(self, registry_network, retry, orcid_identifier):
        registry_network.fail(ORCID_ADDRESS, requests.Timeout("timed out"))

        with pytest.raises(Retry):
            sync_contributor_identifier(orcid_identifier.pk)

        assert isinstance(retry.call_args.kwargs["exc"], requests.Timeout)

    def test_a_rate_limit_is_retried_after_the_wait_the_registry_asks_for(
        self, registry_network, retry, person, orcid_identifier
    ):
        registry_network.answer(
            ORCID_ADDRESS, {}, status=429, headers={"Retry-After": "120"}
        )

        with pytest.raises(Retry):
            sync_contributor_identifier(orcid_identifier.pk)

        assert retry.call_args.kwargs["countdown"] == 120
        person.refresh_from_db()
        assert person.sync_status == SyncStatus.FAILED

    def test_a_rate_limit_without_a_wait_is_retried_with_a_growing_delay(
        self, registry_network, retry, orcid_identifier
    ):
        registry_network.answer(ORCID_ADDRESS, {}, status=429)

        with pytest.raises(Retry):
            sync_contributor_identifier(orcid_identifier.pk)

        assert isinstance(retry.call_args.kwargs["exc"], RegistryRateLimited)


class TestSecondsToWait:
    def test_reads_a_number_of_seconds(self):
        assert seconds_to_wait("120") == 120

    def test_reads_an_http_date(self):
        until = timezone.now() + timedelta(hours=1)

        assert 3500 <= seconds_to_wait(format_datetime(until, usegmt=True)) <= 3600

    @pytest.mark.parametrize("value", [None, "", "soon"])
    def test_a_value_that_says_nothing_is_none(self, value):
        assert seconds_to_wait(value) is None


@pytest.mark.django_db
class TestIdentifierChangeSync:
    def test_a_changed_value_syncs_the_new_identifier(
        self,
        orcid_identifier,
        person,
        registry_network,
        recorded,
        django_capture_on_commit_callbacks,
    ):
        new_address = "https://pub.orcid.org/v3.0/0000-0002-1825-0097"
        registry_network.answer(new_address, recorded("orcid-record"))
        orcid_identifier.value = "0000-0002-1825-0097"

        with django_capture_on_commit_callbacks(execute=True):
            orcid_identifier.save()

        assert [call.url for call in registry_network.calls] == [new_address]
        person.refresh_from_db()
        assert person.sync_status == SyncStatus.SUCCEEDED

    def test_a_save_that_changes_nothing_asks_no_registry(
        self, orcid_identifier, registry_network, django_capture_on_commit_callbacks
    ):
        with django_capture_on_commit_callbacks(execute=True):
            orcid_identifier.save()

        assert registry_network.calls == []


@pytest.mark.django_db
class TestPeriodicRefresh:
    def test_every_identifier_with_data_is_synced(
        self,
        orcid_identifier,
        ror_identifier,
        person,
        organization,
        registry_network,
        recorded,
    ):
        registry_network.answer(ORCID_ADDRESS, recorded("orcid-record"))
        registry_network.answer(ROR_ADDRESS, recorded("ror-record"))

        result = refresh_all_contributors()

        assert result == 2
        person.refresh_from_db()
        organization.refresh_from_db()
        assert person.sync_status == SyncStatus.SUCCEEDED
        assert organization.sync_status == SyncStatus.SUCCEEDED

    def test_an_identifier_with_no_registry_is_left_alone(
        self, person, registry_network
    ):
        ContributorIdentifier.objects.create(
            related=person,
            type_id=f"{IDENTIFIER_TYPES}/researcher-id",
            value="custom-id-123",
        )

        assert refresh_all_contributors() == 0
        assert registry_network.calls == []

    def test_the_refresh_exists_once_and_is_enabled(self):
        periodic_tasks = PeriodicTask.objects.filter(task=REFRESH_TASK)

        assert periodic_tasks.count() == 1
        assert periodic_tasks.get().enabled is True

    def test_seeding_again_leaves_a_changed_refresh_unchanged(self):
        seed_refresh_task()
        periodic_task = PeriodicTask.objects.get(task=REFRESH_TASK)
        monthly = CrontabSchedule.objects.create(
            minute="30", hour="1", day_of_month="1", timezone=settings.TIME_ZONE
        )
        PeriodicTask.objects.filter(pk=periodic_task.pk).update(
            crontab=monthly, enabled=False
        )

        seed_refresh_task()

        periodic_task.refresh_from_db()
        assert periodic_task.crontab == monthly
        assert periodic_task.enabled is False
        assert PeriodicTask.objects.filter(task=REFRESH_TASK).count() == 1
