"""A format request costs the same number of queries however many records a dataset holds."""

import pytest
from django.db import connection
from django.test.utils import CaptureQueriesContext
from rest_framework.test import APIClient

from demo.factories import RockSampleFactory, XRFMeasurementFactory
from fairdm.factories import DatasetFactory
from fairdm.utils.choices import Visibility

KEYS = ("datacite", "datacite-xml", "jsonld")


def queries_for(dataset, key):
    client = APIClient()
    with CaptureQueriesContext(connection) as captured:
        response = client.get(dataset.get_api_url(), {"format": key})
    assert response.status_code == 200
    return len(captured)


@pytest.mark.django_db
class TestQueriesDoNotGrowWithRows:
    @pytest.mark.parametrize("key", KEYS)
    def test_more_samples_and_measurements_cost_no_more_queries(self, key):
        dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
        sample = RockSampleFactory(dataset=dataset)
        XRFMeasurementFactory(dataset=dataset, sample=sample)
        queries_for(dataset, key)
        few = queries_for(dataset, key)

        for _ in range(8):
            sample = RockSampleFactory(dataset=dataset)
            XRFMeasurementFactory(dataset=dataset, sample=sample)

        assert queries_for(dataset, key) == few
