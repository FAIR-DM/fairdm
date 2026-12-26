"""Plugins attach to every model they are registered against."""

import pytest
from django.core import checks
from django.urls import reverse

from fairdm import plugins
from fairdm.contrib.contributors.models import Contributor
from fairdm.core.dataset.models import Dataset
from fairdm.core.measurement.models import Measurement
from fairdm.core.project.models import Project
from fairdm.contrib.plugins.report import PLUGIN_REPORT_TAG, report_messages
from fairdm.core.sample.models import Sample
from tests.registry_models.models import ConcreteSample, Station

registry = plugins.registry


@pytest.mark.django_db
class TestServing:
    def test_a_model_no_url_configuration_mounts_is_served(self, client):
        station = Station.objects.create(name="Alpha")

        response = client.get(f"/stations/{station.uuid}/station-readings/")

        assert response.status_code == 200
        assert response.context["base_object"] == station

    def test_its_address_reverses_from_the_record(self):
        station = Station.objects.create(name="Alpha")

        assert plugins.reverse(station, "station-readings") == (
            f"/stations/{station.uuid}/station-readings/"
        )

    def test_a_mounted_page_keeps_its_own_rule(self, client):
        station = Station.objects.create(name="Alpha")

        response = client.get(f"/stations/{station.uuid}/station-staff-only/")

        assert response.status_code in (302, 403, 404)

    def test_a_record_that_does_not_exist_answers_404(self, client):
        response = client.get(
            "/stations/00000000-0000-0000-0000-000000000000/station-readings/"
        )

        assert response.status_code == 404

    @pytest.mark.parametrize(
        ("model", "prefix"),
        [
            (Project, "projects"),
            (Dataset, "datasets"),
            (Sample, "samples"),
            (Measurement, "measurements"),
            (Contributor, "contributor"),
        ],
    )
    def test_the_core_record_types_keep_their_addresses(self, model, prefix):
        assert registry.prefix_for(model) == prefix


class TestReport:
    def attachments(self):
        return {a.model: a for a in registry.attachments()}

    def test_it_lists_where_a_plugin_attached(self):
        station = self.attachments()[Station]

        assert station.address == "/stations/<str:uuid>/"
        assert "StationReadings" in station.plugins
        assert station.problem is None

    def test_it_names_a_model_with_no_attachment_point(self):
        concrete = self.attachments()[ConcreteSample]

        assert concrete.address is None
        assert "ConcreteSampleNotes" in concrete.plugins
        assert "Sample" in concrete.problem

    def test_start_up_prints_the_report(self):
        messages = [
            message
            for message in report_messages()
            if message.level == checks.INFO
        ]
        text = " ".join(message.msg for message in messages)

        assert "StationReadings" in text
        assert "/stations/<str:uuid>/" in text
        assert "ConcreteSampleNotes" in text
        assert Station.__name__ in text

    def test_the_system_check_runs_the_report(self):
        found = checks.run_checks(tags=[PLUGIN_REPORT_TAG])

        assert any("StationReadings" in message.msg for message in found)

