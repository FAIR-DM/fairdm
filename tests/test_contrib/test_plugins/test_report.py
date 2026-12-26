"""The start-up report of where each plugin attached."""

from django.core import checks

from fairdm import plugins
from fairdm.contrib.plugins.report import PLUGIN_REPORT_TAG, report_messages
from tests.registry_models.models import ConcreteSample, Station

registry = plugins.registry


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
            message for message in report_messages() if message.level == checks.INFO
        ]
        text = " ".join(message.msg for message in messages)

        assert "StationReadings" in text
        assert "/stations/<str:uuid>/" in text
        assert "ConcreteSampleNotes" in text
        assert Station.__name__ in text

    def test_the_system_check_runs_the_report(self):
        found = checks.run_checks(tags=[PLUGIN_REPORT_TAG])

        assert any("StationReadings" in message.msg for message in found)
