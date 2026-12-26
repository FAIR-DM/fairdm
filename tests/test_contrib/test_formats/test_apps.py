"""A format an app registers from ready() is offered on the kinds it names."""

import importlib.util
import json
import re
import sys
import types
from pathlib import Path

import pytest
from django.test import Client

from fairdm.contrib.formats.publication import publisher_schemas
from fairdm.contrib.formats.registry import formats
from fairdm.factories import DatasetFactory, ProjectFactory
from fairdm.utils.choices import Visibility

EXAMPLE = (
    Path(__file__).parents[3] / "docs/portal-developers/example/sediments" / "apps.py"
)
KEY = "dataset-summary"
MEDIA_TYPE = "application/x-dataset-summary+json"


@pytest.fixture
def how_to_example(monkeypatch):
    """Run the API guide's example as written, on a list restored afterwards."""
    monkeypatch.setattr(formats, "by_key", dict(formats.by_key))
    monkeypatch.setattr(publisher_schemas, "by_key", dict(publisher_schemas.by_key))
    spec = importlib.util.spec_from_file_location("how_to_example", EXAMPLE)
    module = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, "how_to_example", module)
    spec.loader.exec_module(module)
    portal = types.ModuleType("sediments")
    portal.__file__ = str(EXAMPLE)
    config = module.SedimentsConfig("sediments", portal)
    config.ready()
    return module


@pytest.fixture
def records(db):
    return {
        "dataset": DatasetFactory(visibility=Visibility.PUBLIC, published=True),
        "project": ProjectFactory(funding=None, visibility=Visibility.PUBLIC),
    }


@pytest.mark.django_db
class TestRegisteringAFormat:
    def test_the_list_finds_the_format_by_key_and_media_type(self, how_to_example):
        assert formats.get(KEY).media_type == MEDIA_TYPE
        assert formats.by_media_type(MEDIA_TYPE) is formats.get(KEY)

    def test_only_the_kind_it_names_has_the_format(self, how_to_example, records):
        has = {
            kind: KEY in [f.key for f in formats.for_record(record)]
            for kind, record in records.items()
        }

        assert has == {"dataset": True, "project": False}

    def test_the_api_writes_a_dataset_with_the_writer_by_key_and_by_media_type(
        self, how_to_example, records
    ):
        client = Client()
        record = records["dataset"]
        address = record.get_api_url()

        by_key = client.get(address, {"format": KEY})
        by_accept = client.get(address, HTTP_ACCEPT=MEDIA_TYPE)

        assert by_key.status_code == by_accept.status_code == 200
        assert by_key["Content-Type"].startswith(MEDIA_TYPE)
        assert by_key.content == by_accept.content
        assert json.loads(by_key.content) == {
            "name": record.name,
            "uuid": str(record.uuid),
        }

    def test_the_api_refuses_a_project_the_format(self, how_to_example, records):
        response = Client().get(records["project"].get_api_url(), {"format": KEY})

        assert response.status_code == 406

    def test_the_dataset_page_redirects_to_it_and_offers_it_in_link_and_head(
        self, how_to_example, records
    ):
        client = Client()
        page = records["dataset"].get_absolute_url()
        address = f"{records['dataset'].get_api_url()}?format={KEY}"

        redirect = client.get(page, {"format": KEY})
        answer = client.get(page)

        assert redirect.status_code == 303
        assert redirect["Location"] == address
        absolute = f"http://testserver{address}"
        assert f'<{absolute}>; rel="describedby"; type="{MEDIA_TYPE}"' in answer["Link"]
        assert re.search(
            rf'<link[^>]*rel="describedby"[^>]*href="{re.escape(absolute)}"'
            rf'|<link[^>]*href="{re.escape(absolute)}"[^>]*rel="describedby"',
            answer.content.decode(),
        )

    def test_no_project_page_offers_it(self, how_to_example, records):
        client = Client()
        page = records["project"].get_absolute_url()

        redirect = client.get(page, {"format": KEY})
        answer = client.get(page)

        assert redirect.status_code == 200
        assert KEY not in answer["Link"]
        assert MEDIA_TYPE not in answer.content.decode()
