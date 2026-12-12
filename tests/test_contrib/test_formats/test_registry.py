"""The list of metadata formats: lookup, order and the refusal of a duplicate."""

import pytest
from django.core.exceptions import ImproperlyConfigured

from demo.factories import RockSampleFactory, XRFMeasurementFactory
from fairdm.contrib.formats.registry import FormatList, MetadataFormat, formats, kind_of
from fairdm.factories import (
    DatasetFactory,
    OrganizationFactory,
    PersonFactory,
    ProjectFactory,
)

ALL_KINDS = ("project", "dataset", "sample", "measurement", "person", "organization")
WORKS = ("project", "dataset", "sample", "measurement")


def make_format(key, family="json", kinds=ALL_KINDS, media_type=None, name=None):
    return MetadataFormat(
        key=key,
        name=name or key.title(),
        media_type=media_type or f"application/x-{key}",
        extension=key,
        summary=f"The record as {key}.",
        family=family,
        kinds=kinds,
    )


class TestFormatList:
    def test_a_format_is_found_by_its_key_and_by_its_media_type(self):
        formats = FormatList()
        found = make_format("json", media_type="application/json")
        formats.register(found)

        assert formats.get("json") is found
        assert formats.by_media_type("application/json") is found
        assert formats.get("absent") is None
        assert formats.by_media_type("text/absent") is None

    def test_formats_come_in_family_order_whatever_the_order_they_were_added(self):
        formats = FormatList()
        for key, family in (
            ("ris", "citation"),
            ("xml", "xml"),
            ("jsonld", "json"),
            ("json", "json"),
        ):
            formats.register(make_format(key, family=family))

        assert [f.key for f in formats.for_kind("dataset")] == [
            "jsonld",
            "json",
            "xml",
            "ris",
        ]

    def test_a_kind_a_format_lacks_is_left_out(self):
        formats = FormatList()
        formats.register(make_format("json"))
        formats.register(make_format("xml", family="xml", kinds=WORKS))

        assert [f.key for f in formats.for_kind("person")] == ["json"]
        assert [f.key for f in formats.for_kind("project")] == ["json", "xml"]

    def test_a_duplicate_key_stops_with_a_message_naming_both_formats(self):
        formats = FormatList()
        formats.register(make_format("json", name="First"))

        with pytest.raises(ImproperlyConfigured) as raised:
            formats.register(
                make_format("json", name="Second", media_type="application/other")
            )

        assert "First" in str(raised.value)
        assert "Second" in str(raised.value)

    def test_a_duplicate_media_type_stops_with_a_message_naming_both_formats(self):
        formats = FormatList()
        formats.register(make_format("one", name="First", media_type="text/same"))

        with pytest.raises(ImproperlyConfigured) as raised:
            formats.register(make_format("two", name="Second", media_type="text/same"))

        assert "First" in str(raised.value)
        assert "Second" in str(raised.value)

    def test_a_family_or_a_kind_the_list_does_not_know_stops(self):
        formats = FormatList()

        with pytest.raises(ImproperlyConfigured):
            formats.register(make_format("odd", family="binary"))
        with pytest.raises(ImproperlyConfigured):
            formats.register(make_format("odd", kinds=("sample", "galaxy")))


class TestShippedFormats:
    def test_a_kind_has_its_formats_in_the_shipped_order(self):
        assert [f.key for f in formats.for_kind("dataset")] == [
            "json",
            "jsonld",
            "datacite",
            "datacite-xml",
            "text",
            "bibtex",
            "ris",
        ]


@pytest.mark.django_db
class TestForRecord:
    def test_the_formats_of_a_record_are_those_of_its_kind(self):
        formats = FormatList()
        formats.register(make_format("json"))
        formats.register(make_format("xml", family="xml", kinds=WORKS))

        assert [f.key for f in formats.for_record(PersonFactory.create())] == ["json"]
        assert [f.key for f in formats.for_record(ProjectFactory.create())] == [
            "json",
            "xml",
        ]


@pytest.mark.django_db
class TestKindOf:
    def test_each_record_gives_the_name_of_its_kind(self):
        sample = RockSampleFactory.create()
        measurement = XRFMeasurementFactory.create(
            sample=sample, dataset=sample.dataset
        )

        assert {
            "project": kind_of(ProjectFactory.create()),
            "dataset": kind_of(DatasetFactory.create()),
            "sample": kind_of(sample),
            "measurement": kind_of(measurement),
            "person": kind_of(PersonFactory.create()),
            "organization": kind_of(OrganizationFactory.create()),
        } == {name: name for name in ALL_KINDS}

    def test_something_that_is_not_a_record_has_no_kind(self):
        assert kind_of(object()) is None
