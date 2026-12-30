"""The Samples and Measurements tabs of a dataset, a project and a contributor, and a
sample's Measurements tab.
"""

import django_tables2 as tables
import pytest
from bs4 import BeautifulSoup
from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from demo.factories import (
    ICP_MS_MeasurementFactory,
    RockSampleFactory,
    SoilSampleFactory,
    WaterSampleFactory,
    XRFMeasurementFactory,
)
from demo.models import (
    ICP_MS_Measurement,
    RockSample,
    SoilSample,
    XRFMeasurement,
)
from fairdm.contrib.collections.plugins import Measurements, SampleMeasurements
from fairdm.contrib.collections.tables import MeasurementTable, SampleTable
from fairdm.contributors.choices import ContributionLevel
from fairdm.contributors.models import Organization
from fairdm.core.sample.models import Sample
from fairdm.factories import (
    AffiliationFactory,
    ContributionFactory,
    DatasetFactory,
    OrganizationFactory,
    PersonFactory,
    ProjectFactory,
    UserFactory,
)
from fairdm.registry import registry
from fairdm.utils.choices import Visibility

pytestmark = pytest.mark.django_db


def address(dataset, kind, type_model=None):
    """Return the address of a dataset's tab, or of one type beneath it."""
    kwargs = {"uuid": dataset.uuid}
    if type_model is None:
        return reverse(f"dataset:{kind}", kwargs=kwargs)
    slug = registry.get_for_model(type_model).get_slug()
    return reverse(f"dataset:{kind}", kwargs={**kwargs, "type": slug})


def listed(response):
    """Return the records one page of the response's table lists."""
    return [row.record for row in response.context["table"].page.object_list]


def tab_links(response, dataset):
    """Return the addresses of the two tabs that the response's tab strip offers.

    The strip is the list that holds the dataset's Overview and Contributors tabs, which every
    viewer of a public dataset is offered.
    """
    page = BeautifulSoup(response.content, "html.parser")
    anchors = {dataset.get_absolute_url(), address(dataset, "contribution-list")}
    strips = [
        [a["href"] for a in ul.find_all("a", href=True)] for ul in page.find_all("ul")
    ]
    strip = min((hrefs for hrefs in strips if anchors <= set(hrefs)), key=len)
    wanted = {address(dataset, "samples"), address(dataset, "measurements")}
    return wanted & set(strip)


def held(response):
    """Return the counts of the types a tab holds records of, in the order offered."""
    return [e["count"] for e in response.context["type_entries"] if e["count"]]


def query_count(client, url):
    """Return how many queries a page costs once the per-process caches are warm."""
    client.get(url)
    with CaptureQueriesContext(connection) as queries:
        assert client.get(url).status_code == 200
    return len(queries)


def team_member(dataset, level=ContributionLevel.VIEW):
    """Return a user listed on the dataset at the given level."""
    user = UserFactory()
    ContributionFactory(content_object=dataset, contributor=user, level=level)
    return user


@pytest.fixture
def dataset():
    """A published dataset with three rocks and two soils, three XRF and two ICP-MS runs."""
    dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
    rocks = RockSampleFactory.create_batch(3, dataset=dataset)
    SoilSampleFactory.create_batch(2, dataset=dataset)
    XRFMeasurementFactory.create_batch(3, dataset=dataset, sample=rocks[0])
    ICP_MS_MeasurementFactory.create_batch(2, dataset=dataset, sample=rocks[1])
    dataset.rocks = rocks
    return dataset


class TestDatasetRecords:
    def test_each_tab_lists_the_most_numerous_type_of_only_this_dataset(
        self, client, dataset
    ):
        other = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
        foreign = RockSampleFactory.create_batch(2, dataset=other)
        XRFMeasurementFactory.create_batch(2, dataset=other, sample=foreign[0])

        samples = client.get(address(dataset, "samples"))
        measurements = client.get(address(dataset, "measurements"))

        assert samples.status_code == measurements.status_code == 200
        assert {r.pk for r in listed(samples)} == {r.pk for r in dataset.rocks}
        assert {type(r) for r in listed(measurements)} == {XRFMeasurement}
        assert len(listed(measurements)) == 3

    def test_every_registered_type_is_offered_with_its_count_and_the_held_ones_lead(
        self, client, dataset
    ):
        samples = client.get(address(dataset, "samples"))
        measurements = client.get(address(dataset, "measurements"))

        assert held(samples) == [3, 2]
        assert held(measurements) == [3, 2]
        assert len(samples.context["type_entries"]) == len(registry.samples)
        assert len(measurements.context["type_entries"]) == len(registry.measurements)
        assert [e["url"] for e in samples.context["type_entries"]][:2] == [
            address(dataset, "samples", RockSample),
            address(dataset, "samples", SoilSample),
        ]
        assert {e["count"] for e in samples.context["type_entries"][2:]} == {0}

    def test_a_tie_in_counts_is_ordered_by_name(self, client):
        dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
        SoilSampleFactory(dataset=dataset)
        RockSampleFactory(dataset=dataset)

        entries = client.get(address(dataset, "samples")).context["type_entries"]

        assert [e["count"] for e in entries][:2] == [1, 1]
        assert entries == sorted(entries, key=lambda e: (-e["count"], e["name"]))

    def test_a_types_own_address_shows_that_type(self, client, dataset):
        response = client.get(address(dataset, "samples", SoilSample))

        assert response.status_code == 200
        assert {type(r) for r in listed(response)} == {SoilSample}
        assert len(listed(response)) == 2
        current = [e for e in response.context["type_entries"] if e["is_current"]]
        assert [e["count"] for e in current] == [2]

    def test_a_type_the_dataset_holds_none_of_is_shown_with_a_count_of_nought(
        self, client
    ):
        dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
        RockSampleFactory(dataset=dataset)

        response = client.get(address(dataset, "samples", SoilSample))

        assert response.status_code == 200
        assert listed(response) == []
        current = response.context["current_type"]
        assert current["url"] == address(dataset, "samples", SoilSample)
        assert current["count"] == 0

    def test_an_unregistered_slug_is_not_found(self, client, dataset):
        url = reverse(
            "dataset:samples", kwargs={"uuid": dataset.uuid, "type": "no-such"}
        )

        assert client.get(url).status_code == 404

    def test_a_measurement_on_another_datasets_sample_is_listed_with_its_own_dataset(
        self, client, dataset
    ):
        other = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
        borrowed = RockSampleFactory(dataset=other)
        measurement = XRFMeasurementFactory(dataset=dataset, sample=borrowed)

        measurements = client.get(address(dataset, "measurements"))
        samples = client.get(address(other, "samples"))
        elsewhere = client.get(address(dataset, "samples"))

        assert measurement.pk in {r.pk for r in listed(measurements)}
        assert borrowed.pk in {r.pk for r in listed(samples)}
        assert borrowed.pk not in {r.pk for r in listed(elsewhere)}

    def test_a_private_dataset_is_not_found_to_a_visitor_and_open_to_its_team(
        self, client
    ):
        dataset = DatasetFactory(visibility=Visibility.PRIVATE, published=False)
        rock = RockSampleFactory(dataset=dataset)
        XRFMeasurementFactory(dataset=dataset, sample=rock)

        assert client.get(address(dataset, "samples")).status_code == 404
        assert client.get(address(dataset, "measurements")).status_code == 404

        client.force_login(team_member(dataset))
        assert client.get(address(dataset, "samples")).status_code == 200
        assert client.get(address(dataset, "measurements")).status_code == 200

    def test_each_rows_name_links_to_the_record(self, client, dataset):
        response = client.get(address(dataset, "samples"))

        for record in dataset.rocks:
            assert f'href="{record.get_absolute_url()}"' in response.content.decode()

    def test_a_sample_page_has_no_samples_tab(self, client, dataset):
        sample = dataset.rocks[0]

        response = client.get(sample.get_absolute_url())

        page = BeautifulSoup(response.content, "html.parser")
        tabs = [
            a["href"]
            for a in page.find_all("a", href=True)
            if a["href"].startswith(sample.get_absolute_url())
        ]
        assert tabs  # the sample's own tab strip is there
        assert not [h for h in tabs if h.rstrip("/").endswith("samples")]


class TestRecordState:
    @pytest.fixture
    def waiting(self):
        """A public dataset not yet published, holding a rock and its measurement."""
        dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=False)
        rock = RockSampleFactory(dataset=dataset)
        XRFMeasurementFactory(dataset=dataset, sample=rock)
        return dataset

    def test_a_visitor_is_offered_neither_tab_and_both_addresses_are_not_found(
        self, client, waiting
    ):
        overview = client.get(waiting.get_absolute_url())

        assert overview.status_code == 200
        assert tab_links(overview, waiting) == set()
        assert client.get(address(waiting, "samples")).status_code == 404
        assert client.get(address(waiting, "measurements")).status_code == 404
        assert client.get(address(waiting, "samples", RockSample)).status_code == 404

    @pytest.mark.slow
    def test_the_team_gets_both_tabs_and_the_rows(self, client, waiting):
        client.force_login(team_member(waiting))

        overview = client.get(waiting.get_absolute_url())
        samples = client.get(address(waiting, "samples"))
        measurements = client.get(address(waiting, "measurements"))

        assert tab_links(overview, waiting) == {
            address(waiting, "samples"),
            address(waiting, "measurements"),
        }
        assert samples.context["record_state"] == "listed"
        assert len(listed(samples)) == 1
        assert len(listed(measurements)) == 1

    @pytest.mark.parametrize(
        ("kind", "types"), [("samples", "samples"), ("measurements", "measurements")]
    )
    def test_a_dataset_holding_nothing_still_offers_every_type_with_a_count_of_nought(
        self, client, kind, types
    ):
        dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=True)

        overview = client.get(dataset.get_absolute_url())
        response = client.get(address(dataset, kind))

        entries = response.context["type_entries"]
        assert len(tab_links(overview, dataset)) == 2
        assert response.status_code == 200
        assert response.context["record_state"] == "listed"
        assert len(entries) == len(getattr(registry, types))
        assert {e["count"] for e in entries} == {0}
        assert [e["is_current"] for e in entries].count(True) == 1
        assert listed(response) == []

    def test_an_unpublished_dataset_holding_nothing_lists_every_type_for_its_team(
        self, client
    ):
        dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=False)
        client.force_login(team_member(dataset))

        response = client.get(address(dataset, "samples"))

        assert response.status_code == 200
        assert {e["count"] for e in response.context["type_entries"]} == {0}
        assert len(tab_links(client.get(dataset.get_absolute_url()), dataset)) == 2

    def test_with_no_measurement_type_registered_the_tab_is_empty(
        self, client, monkeypatch
    ):
        dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
        monkeypatch.setattr(type(registry), "measurements", property(lambda self: []))

        response = client.get(address(dataset, "measurements"))

        assert response.status_code == 200
        assert response.context["record_state"] == "empty"


def table_of(response):
    """Return the table the response drew."""
    return response.context["table"]


def cell(response, record, column):
    """Return what the table drew in a record's cell of a column."""
    row = next(
        r for r in table_of(response).page.object_list if r.record.pk == record.pk
    )
    return str(row.get_cell(column))


@pytest.fixture
def sample_dataset():
    """A published dataset and a hidden-sample measurement, an openable one and a foreign one.

    The hidden sample belongs to a dataset that is not published, so a visitor may not
    open it. The foreign measurement belongs to another dataset and shares a name with an
    own one.
    """
    dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
    other = DatasetFactory(visibility=Visibility.PUBLIC, published=False)
    shown = RockSampleFactory(dataset=dataset, name="Granite-shown")
    hidden = RockSampleFactory(dataset=other, name="Zq-hidden-sample")
    also_hidden = RockSampleFactory(dataset=other, name="Zq-also-hidden")
    own = XRFMeasurementFactory(dataset=dataset, sample=shown, name="needle own")
    behind = XRFMeasurementFactory(dataset=dataset, sample=hidden, name="needle behind")
    behind_too = XRFMeasurementFactory(dataset=dataset, sample=also_hidden)
    foreign_dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
    foreign = XRFMeasurementFactory(
        dataset=foreign_dataset,
        sample=RockSampleFactory(dataset=foreign_dataset),
        name="needle foreign",
    )
    dataset.other = other
    dataset.records = {
        "shown": shown,
        "hidden": hidden,
        "also_hidden": also_hidden,
        "own": own,
        "behind": behind,
        "behind_too": behind_too,
        "foreign": foreign,
    }
    return dataset


class TestRecordTable:
    def test_the_tab_draws_the_listings_table_pinning_the_dataset_then_the_name(
        self, client, sample_dataset
    ):
        measurements = client.get(address(sample_dataset, "measurements"))
        samples = client.get(address(sample_dataset, "samples"))

        for response in (measurements, samples):
            table = table_of(response)
            assert [c.name for c in table.columns][:2] == ["dataset", "name"]
        assert "sample" in [c.name for c in table_of(measurements).columns]

    def test_a_sample_the_viewer_may_open_is_linked(self, client, sample_dataset):
        shown = sample_dataset.records["shown"]
        response = client.get(address(sample_dataset, "measurements"))

        drawn = cell(response, sample_dataset.records["own"], "sample")

        assert f'href="{shown.get_absolute_url()}"' in drawn

    def test_a_sample_the_viewer_may_not_see_is_never_named_or_linked(
        self, client, sample_dataset
    ):
        response = client.get(address(sample_dataset, "measurements"))

        drawn = cell(response, sample_dataset.records["behind"], "sample")
        assert "Zq-hidden-sample" not in drawn
        assert "href" not in drawn
        assert "Zq-hidden-sample" not in response.content.decode()
        assert "Zq-also-hidden" not in response.content.decode()

    def test_a_sample_in_a_private_dataset_is_never_named_to_a_visitor(self, client):
        dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
        private = DatasetFactory(visibility=Visibility.PRIVATE, published=False)
        hidden = RockSampleFactory(dataset=private, name="Zq-private-name")
        run = XRFMeasurementFactory(dataset=dataset, sample=hidden)

        response = client.get(address(dataset, "measurements"))

        assert run.pk in {r.pk for r in listed(response)}
        assert "Zq-private-name" not in response.content.decode()

    def test_search_filter_and_sort_stay_within_the_dataset(
        self, client, sample_dataset
    ):
        url = address(sample_dataset, "measurements")
        own = {r.pk for r in XRFMeasurement.all_objects.filter(dataset=sample_dataset)}

        searched = listed(client.get(url, {"q": "needle"}))
        sorted_up = listed(client.get(url, {"sort": "name"}))
        sorted_down = listed(client.get(url, {"sort": "-name"}))

        assert {r.name for r in searched} == {"needle own", "needle behind"}
        assert {r.pk for r in sorted_up} == {r.pk for r in sorted_down} == own
        assert [r.name for r in sorted_up] == sorted(r.name for r in sorted_up)
        assert [r.name for r in sorted_down] == [r.name for r in sorted_up][::-1]

    def test_a_filter_narrows_within_the_dataset(self, client, sample_dataset):
        url = address(sample_dataset, "measurements")
        sample_dataset.records["foreign"].__class__.objects.filter(
            pk=sample_dataset.records["foreign"].pk
        ).update(element="Fe")
        XRFMeasurement.all_objects.filter(dataset=sample_dataset).update(element="Si")
        XRFMeasurement.all_objects.filter(pk=sample_dataset.records["own"].pk).update(
            element="Fe"
        )

        rows = listed(client.get(url, {"element": "Fe"}))

        assert [r.pk for r in rows] == [sample_dataset.records["own"].pk]

    def test_the_order_of_a_generated_table_ends_in_a_unique_key(
        self, client, sample_dataset
    ):
        url = address(sample_dataset, "measurements")

        for params in ({}, {"sort": "name"}, {"sort": "-sample"}):
            ordering = table_of(client.get(url, params)).data.data.query.order_by
            assert str(ordering[-1]).lstrip("-") in ("pk", "id")

    def test_the_order_of_a_declared_table_with_no_order_by_ends_in_a_unique_key(
        self, client, sample_dataset, monkeypatch
    ):
        class Plain(tables.Table):
            name = tables.Column()

            class Meta:
                model = XRFMeasurement
                fields = ("name",)

        monkeypatch.setattr(Measurements, "get_table_class", lambda self: Plain)

        response = client.get(address(sample_dataset, "measurements"))

        ordering = table_of(response).data.data.query.order_by
        assert str(ordering[-1]).lstrip("-") in ("pk", "id")

    def test_a_table_that_leaves_out_the_name_column_is_still_listed(
        self, client, sample_dataset, monkeypatch
    ):
        class Nameless(MeasurementTable):
            class Meta(MeasurementTable.Meta):
                model = XRFMeasurement
                exclude = ["name"]

        monkeypatch.setattr(Measurements, "get_table_class", lambda self: Nameless)

        response = client.get(address(sample_dataset, "measurements"))

        assert response.status_code == 200
        assert "name" not in table_of(response).columns.names()

    def test_the_tab_keeps_the_exclusions_a_table_declares(
        self, client, sample_dataset, monkeypatch
    ):
        class Narrow(MeasurementTable):
            class Meta(MeasurementTable.Meta):
                model = XRFMeasurement
                exclude = ["sample"]

        monkeypatch.setattr(Measurements, "get_table_class", lambda self: Narrow)

        columns = table_of(
            client.get(address(sample_dataset, "measurements"))
        ).columns.names()

        assert "sample" not in columns
        assert "polymorphic_ctype" not in columns

    def test_the_sample_is_opened_by_the_viewers_own_credit_on_that_sample_alone(
        self, client, sample_dataset
    ):
        hidden = sample_dataset.records["hidden"]
        user = UserFactory()
        ContributionFactory(
            content_object=hidden, contributor=user, level=ContributionLevel.VIEW
        )
        client.force_login(user)

        response = client.get(address(sample_dataset, "measurements"))

        opened = cell(response, sample_dataset.records["behind"], "sample")
        assert f'href="{hidden.get_absolute_url()}"' in opened
        assert (
            cell(response, sample_dataset.records["behind_too"], "sample")
            == "Not shown"
        )

    def test_the_team_of_the_samples_dataset_may_open_the_sample(
        self, client, sample_dataset
    ):
        client.force_login(team_member(sample_dataset.other))

        response = client.get(address(sample_dataset, "measurements"))

        opened = cell(response, sample_dataset.records["behind"], "sample")
        assert "href=" in opened

    @pytest.mark.parametrize("sort", ["sample", "-sample"])
    def test_sorting_by_sample_puts_the_hidden_samples_in_one_block_after_the_named(
        self, client, sample_dataset, sort
    ):
        response = client.get(address(sample_dataset, "measurements"), {"sort": sort})

        rows = listed(response)
        hidden_flags = [bool(r.sample_open) for r in rows]
        assert hidden_flags == sorted(hidden_flags, reverse=True)
        assert hidden_flags.count(False) == 2
        named = [r.sample.name for r in rows if r.sample_open]
        assert named == sorted(named, reverse=sort.startswith("-"))

    def test_the_hidden_samples_keep_one_order_whichever_way_the_sort_runs(
        self, client, sample_dataset
    ):
        url = address(sample_dataset, "measurements")

        def hidden_block(sort):
            rows = listed(client.get(url, {"sort": sort}))
            return [r.pk for r in rows if not r.sample_open]

        ascending = hidden_block("sample")
        assert len(ascending) == 2
        assert hidden_block("-sample") == ascending


class TestRecordColumns:
    def test_a_dataset_the_viewer_may_open_is_linked_and_otherwise_not_named(
        self, dataset
    ):
        from types import SimpleNamespace

        from fairdm.contrib.collections.plugins import DatasetColumn

        column = DatasetColumn()

        opened = column.render(SimpleNamespace(dataset_open=True), dataset)
        closed = column.render(SimpleNamespace(dataset_open=False), dataset)

        assert f'href="{dataset.get_absolute_url()}"' in opened
        assert "href" not in closed
        assert dataset.name not in closed

    def test_the_tab_marks_each_row_with_whether_its_dataset_and_sample_open(
        self, client, sample_dataset
    ):
        rows = listed(client.get(address(sample_dataset, "measurements")))

        assert {r.dataset_open for r in rows} == {True}
        by_pk = {r.pk: r.sample_open for r in rows}
        assert by_pk[sample_dataset.records["own"].pk] is True
        assert by_pk[sample_dataset.records["behind"].pk] is False


class TestRecordChoices:
    @staticmethod
    def offered_samples(response, user):
        """Return the samples the page's sample filter offers the request's user."""
        field = response.context["filter"].filters["sample"].field
        view = field.view_class.for_scope(field.scope)()
        return set(view.offered(user))

    def test_a_team_members_sample_filter_offers_their_unpublished_samples(
        self, client
    ):
        dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=False)
        sample = RockSampleFactory(dataset=dataset)
        XRFMeasurementFactory(dataset=dataset, sample=sample)
        member = team_member(dataset)
        client.force_login(member)

        response = client.get(address(dataset, "measurements"))

        field = response.context["filter"].filters["sample"].field
        assert field.scope == "view"
        assert sample in self.offered_samples(response, member)

    def test_a_visitors_sample_filter_offers_no_unpublished_sample(self, client):
        dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
        shown = RockSampleFactory(dataset=dataset)
        XRFMeasurementFactory(dataset=dataset, sample=shown)
        waiting_dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=False)
        waiting = RockSampleFactory(dataset=waiting_dataset)

        response = client.get(address(dataset, "measurements"))

        offered = self.offered_samples(response, response.wsgi_request.user)
        assert waiting not in offered
        assert shown in offered

    def test_a_datasets_own_tab_has_no_dataset_filter(self, client, dataset):
        for kind in ("samples", "measurements"):
            response = client.get(address(dataset, kind))

            assert "dataset" not in response.context["filter"].filters


class TestRecordPage:
    @staticmethod
    def page(response):
        return BeautifulSoup(response.content, "html.parser")

    def test_the_trail_ends_in_the_dataset_and_the_kind(self, client, dataset):
        for kind, label in (("samples", "Samples"), ("measurements", "Measurements")):
            response = client.get(address(dataset, kind))

            trail = response.context["page"]["breadcrumbs"]
            assert [crumb["text"] for crumb in trail[-2:]] == [str(dataset), label]
            assert trail[-2]["href"] == dataset.get_absolute_url()

    def test_the_tabs_link_every_registered_type_and_mark_the_current_one(
        self, client, dataset, type_tabs
    ):
        response = client.get(address(dataset, "samples", SoilSample))

        tabs = type_tabs(response)
        assert len(tabs) == len(registry.samples)
        assert {t["url"] for t in tabs} >= {
            address(dataset, "samples", RockSample),
            address(dataset, "samples", SoilSample),
        }
        assert [t["url"] for t in tabs if t["current"]] == [
            address(dataset, "samples", SoilSample)
        ]
        counts = {t["url"]: t["count"] for t in tabs}
        assert counts[address(dataset, "samples", RockSample)] == "3"
        assert counts[address(dataset, "samples", SoilSample)] == "2"

    def test_one_held_type_still_has_a_tab_for_every_registered_type(
        self, client, type_tabs
    ):
        dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
        RockSampleFactory(dataset=dataset)

        tabs = type_tabs(client.get(address(dataset, "samples")))

        assert len(tabs) == len(registry.samples) > 1

    def test_the_filter_panel_is_drawn_where_records_are_listed(self, client, dataset):
        response = client.get(address(dataset, "samples"))

        assert self.page(response).find(id="filterForm") is not None

    def test_an_empty_type_keeps_its_filter_panel_and_toolbar_search(
        self, client, filter_placement
    ):
        dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=True)

        toolbar, _panel = filter_placement(client.get(address(dataset, "samples")))

        assert "q" in toolbar

    def test_the_toolbar_draws_the_mixins_filters_and_leaves_out_the_datasets_own(
        self, client, dataset, filter_placement
    ):
        from fairdm.core.measurement.filters import MeasurementFilterMixin
        from fairdm.core.sample.filters import SampleFilterMixin

        samples, _ = filter_placement(client.get(address(dataset, "samples")))
        measurements, _ = filter_placement(client.get(address(dataset, "measurements")))

        assert samples == set(SampleFilterMixin.toolbar_filters) - {"dataset"}
        assert measurements == set(MeasurementFilterMixin.toolbar_filters) - {"dataset"}


class TestUnregisteredType:
    @pytest.fixture
    def soils_unregistered(self, monkeypatch):
        """Take the soil sample type out of the registry, as a portal that dropped it would."""
        held = {
            model: config
            for model, config in registry._registry.items()
            if model is not SoilSample
        }
        monkeypatch.setattr(registry, "_registry", held)

    def test_records_of_an_unregistered_type_are_listed_under_the_fallback_entry(
        self, client, dataset, soils_unregistered
    ):
        response = client.get(address(dataset, "samples"))

        assert response.status_code == 200
        fallback = reverse(
            "dataset:samples", kwargs={"uuid": dataset.uuid, "type": "other"}
        )
        counts = {e["url"]: e["count"] for e in response.context["type_entries"]}
        assert counts[fallback] == 2

    def test_the_fallback_entry_lists_only_the_unregistered_records_in_the_base_table(
        self, client, dataset, soils_unregistered
    ):
        url = reverse("dataset:samples", kwargs={"uuid": dataset.uuid, "type": "other"})

        response = client.get(url)

        assert response.status_code == 200
        assert {type(r) for r in listed(response)} == {SoilSample}
        assert len(listed(response)) == 2
        assert type(response.context["table"]) is SampleTable

    def test_a_dataset_holding_only_unregistered_records_lists_them_under_the_fallback(
        self, client, soils_unregistered
    ):
        dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
        SoilSampleFactory.create_batch(3, dataset=dataset)
        fallback = reverse(
            "dataset:samples", kwargs={"uuid": dataset.uuid, "type": "other"}
        )

        response = client.get(fallback)

        assert response.status_code == 200
        assert len(listed(response)) == 3
        assert response.context["record_state"] == "listed"

    def test_no_fallback_entry_is_offered_while_every_type_is_registered(
        self, client, dataset
    ):
        response = client.get(address(dataset, "samples"))

        assert all("/other/" not in e["url"] for e in response.context["type_entries"])


class TestRecordQueries:
    @pytest.mark.slow
    def test_the_tabs_cost_the_same_queries_at_one_row_and_at_three(self, client):
        small = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
        large = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
        for dataset, rows in ((small, 1), (large, 3)):
            for _ in range(rows):
                sample = RockSampleFactory(dataset=dataset)
                XRFMeasurementFactory(dataset=dataset, sample=sample)

        for kind in ("samples", "measurements"):
            assert query_count(client, address(small, kind)) == query_count(
                client, address(large, kind)
            ), kind


def project_address(project, kind, type_model=None):
    """Return the address of a project's tab, or of one type beneath it."""
    kwargs = {"uuid": project.uuid}
    if type_model is None:
        return reverse(f"project:{kind}", kwargs=kwargs)
    slug = registry.get_for_model(type_model).get_slug()
    return reverse(f"project:{kind}", kwargs={**kwargs, "type": slug})


def project_member(project, level=ContributionLevel.VIEW):
    """Return a user listed on the project at the given level."""
    user = UserFactory()
    ContributionFactory(content_object=project, contributor=user, level=level)
    return user


def tab_total(client, project, kind):
    """Return how many records a project's tab lists, added up across its types."""
    response = client.get(project_address(project, kind))
    return sum(entry["count"] for entry in response.context["type_entries"])


@pytest.fixture
def project():
    """A public project with a published, an unpublished and a private dataset.

    The published dataset holds two rocks and, as measurements, two XRF runs on the first rock
    and one on a rock of another project's dataset. The unpublished dataset holds two waters
    and the private one three soils and an ICP-MS run on the first soil.
    """
    project = ProjectFactory(visibility=Visibility.PUBLIC)
    published = DatasetFactory(
        project=project, visibility=Visibility.PUBLIC, published=True
    )
    unpublished = DatasetFactory(
        project=project, visibility=Visibility.PUBLIC, published=False
    )
    private = DatasetFactory(
        project=project, visibility=Visibility.PRIVATE, published=False
    )
    rocks = RockSampleFactory.create_batch(2, dataset=published)
    XRFMeasurementFactory.create_batch(2, dataset=published, sample=rocks[0])
    elsewhere = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
    foreign_rock = RockSampleFactory(dataset=elsewhere)
    borrowing = XRFMeasurementFactory(dataset=published, sample=foreign_rock)
    WaterSampleFactory.create_batch(2, dataset=unpublished)
    soils = SoilSampleFactory.create_batch(3, dataset=private)
    ICP_MS_MeasurementFactory(dataset=private, sample=soils[0])
    project.published, project.unpublished, project.private = (
        published,
        unpublished,
        private,
    )
    project.rocks, project.foreign_rock, project.borrowing = (
        rocks,
        foreign_rock,
        borrowing,
    )
    return project


class TestProjectRecords:
    def test_a_visitor_is_listed_the_published_datasets_records_and_nothing_else(
        self, client, project
    ):
        samples = client.get(project_address(project, "samples"))
        measurements = client.get(project_address(project, "measurements"))

        assert samples.status_code == measurements.status_code == 200
        assert {r.pk for r in listed(samples)} == {r.pk for r in project.rocks}
        assert held(samples) == [2]
        assert held(measurements) == [3]
        everything = samples.content.decode() + measurements.content.decode()
        assert project.private.name not in everything
        assert project.unpublished.name not in everything

    def test_a_member_of_the_private_dataset_is_listed_its_records_too(
        self, client, project
    ):
        client.force_login(team_member(project.private))

        samples = client.get(project_address(project, "samples"))
        measurements = client.get(project_address(project, "measurements"))

        assert held(samples) == [3, 2]
        assert held(measurements) == [3, 1]
        assert {type(r) for r in listed(samples)} == {SoilSample}
        assert project.unpublished.name not in samples.content.decode()

    def test_each_row_pins_its_dataset_and_links_it_for_its_team(self, client, project):
        client.force_login(team_member(project.private))

        samples = client.get(project_address(project, "samples", SoilSample))
        rocks = client.get(project_address(project, "samples", RockSample))

        names = [column.name for column in table_of(samples).columns]
        assert names[:2] == ["dataset", "name"]
        soil = listed(samples)[0]
        assert f'href="{project.private.get_absolute_url()}"' in cell(
            samples, soil, "dataset"
        )
        rock = listed(rocks)[0]
        assert f'href="{project.published.get_absolute_url()}"' in cell(
            rocks, rock, "dataset"
        )

    def test_a_measurement_on_another_projects_sample_is_listed_and_the_sample_is_not(
        self, client, project
    ):
        measurements = client.get(project_address(project, "measurements"))
        samples = client.get(project_address(project, "samples"))

        assert project.borrowing.pk in {r.pk for r in listed(measurements)}
        assert project.foreign_rock.pk not in {r.pk for r in listed(samples)}

    def test_a_type_only_a_private_dataset_holds_lists_nothing_to_a_visitor(
        self, client, project
    ):
        for kind, model in (
            ("samples", SoilSample),
            ("measurements", ICP_MS_Measurement),
        ):
            response = client.get(project_address(project, kind, model))

            assert response.status_code == 200
            assert listed(response) == []
            assert response.context["current_type"]["count"] == 0
            assert project.private.name not in response.content.decode()

    @pytest.mark.parametrize("kind", ["samples", "measurements"])
    def test_no_visible_record_is_the_same_empty_as_no_record_at_all(
        self, client, kind
    ):
        none = ProjectFactory(visibility=Visibility.PUBLIC)
        waiting = ProjectFactory(visibility=Visibility.PUBLIC)
        waiting_dataset = DatasetFactory(
            project=waiting, visibility=Visibility.PUBLIC, published=False
        )
        hidden = ProjectFactory(visibility=Visibility.PUBLIC)
        hidden_dataset = DatasetFactory(
            project=hidden, visibility=Visibility.PRIVATE, published=False
        )
        for dataset in (waiting_dataset, hidden_dataset):
            sample = RockSampleFactory(dataset=dataset)
            XRFMeasurementFactory(dataset=dataset, sample=sample)

        answers = []
        for each in (none, waiting, hidden):
            response = client.get(project_address(each, kind))
            answers.append(
                (
                    response.status_code,
                    response.context["record_state"],
                    [e["count"] for e in response.context["type_entries"]],
                    len(listed(response)),
                )
            )

        assert len(set(map(str, answers))) == 1
        status, state, counts, rows = answers[0]
        assert (status, state, rows) == (200, "listed", 0)
        assert counts and set(counts) == {0}

    def test_a_private_project_is_not_found_to_a_visitor_and_open_to_its_team(
        self, client
    ):
        private = ProjectFactory(visibility=Visibility.PRIVATE)
        dataset = DatasetFactory(
            project=private, visibility=Visibility.PUBLIC, published=True
        )
        RockSampleFactory(dataset=dataset)

        assert client.get(project_address(private, "samples")).status_code == 404
        assert client.get(project_address(private, "measurements")).status_code == 404

        client.force_login(project_member(private))
        assert client.get(project_address(private, "samples")).status_code == 200
        assert client.get(project_address(private, "measurements")).status_code == 200

    def test_the_tabs_are_offered_on_the_projects_page(self, client, project):
        response = client.get(project.get_absolute_url())

        links = {
            a["href"]
            for a in BeautifulSoup(response.content, "html.parser").find_all(
                "a", href=True
            )
        }
        assert project_address(project, "samples") in links
        assert project_address(project, "measurements") in links

    def test_the_trail_ends_in_the_project_and_the_kind(self, client, project):
        response = client.get(project_address(project, "samples"))

        trail = response.context["page"]["breadcrumbs"]
        assert trail[-2]["href"] == project.get_absolute_url()
        assert response.context["holder"] == "project"


class TestProjectRecordChoices:
    @staticmethod
    def offered_datasets(response, user):
        """Return the datasets the page's dataset filter offers the request's user."""
        field = response.context["filter"].filters["dataset"].field
        view = field.view_class.for_scope(field.scope)()
        return set(view.offered(user))

    def test_the_dataset_filter_stays_and_offers_the_viewer_what_they_may_see(
        self, client, project
    ):
        response = client.get(project_address(project, "measurements"))

        field = response.context["filter"].filters["dataset"].field
        assert field.scope == "view"
        offered = self.offered_datasets(response, response.wsgi_request.user)
        assert project.published in offered
        assert project.private not in offered

    def test_a_member_of_the_private_dataset_is_offered_it(self, client, project):
        member = team_member(project.private)
        client.force_login(member)

        response = client.get(project_address(project, "measurements"))

        assert project.private in self.offered_datasets(response, member)

    def test_the_sample_filter_offers_no_sample_the_viewer_may_not_see(
        self, client, project
    ):
        response = client.get(project_address(project, "measurements"))

        field = response.context["filter"].filters["sample"].field
        view = field.view_class.for_scope(field.scope)()
        offered = set(view.offered(response.wsgi_request.user))
        assert set(project.rocks) <= offered
        assert not offered & set(Sample.all_objects.filter(dataset=project.private))


def project_figures(page, project):
    """Return the Samples and Measurements figures as ``{tab: value}``, found by their link."""
    figures = {}
    for kind in ("samples", "measurements"):
        link = page.select_one(f'a.ov-figure[href="{project_address(project, kind)}"]')
        if link is not None:
            figures[kind] = link.select_one(".ov-figure__value").get_text(strip=True)
    return figures


class TestProjectOverviewFigures:
    @staticmethod
    def figures(client, project):
        response = client.get(project.get_absolute_url())
        return project_figures(BeautifulSoup(response.content, "html.parser"), project)

    @pytest.mark.slow
    def test_the_figures_link_to_the_tabs_and_equal_their_totals_for_every_viewer(
        self, client, project
    ):
        viewers = {
            "visitor": (None, {"samples": "2", "measurements": "3"}),
            "private member": (
                team_member(project.private),
                {"samples": "5", "measurements": "4"},
            ),
            "team": (
                project_member(project, ContributionLevel.EDIT),
                {"samples": "7", "measurements": "4"},
            ),
        }
        for viewer, expected in viewers.values():
            client.logout()
            if viewer is not None:
                client.force_login(viewer)

            figures = self.figures(client, project)

            assert figures == {
                "samples": str(tab_total(client, project, "samples")),
                "measurements": str(tab_total(client, project, "measurements")),
            }
            assert figures == expected

    def test_the_datasets_figure_counts_the_datasets_the_viewer_may_see(
        self, client, project
    ):
        response = client.get(project.get_absolute_url())

        assert response.context["counts"]["datasets"] == 2
        client.force_login(team_member(project.private))
        response = client.get(project.get_absolute_url())
        assert response.context["counts"]["datasets"] == 3


class TestProjectRecordQueries:
    @staticmethod
    def project_of(rows):
        project = ProjectFactory(visibility=Visibility.PUBLIC)
        dataset = DatasetFactory(
            project=project, visibility=Visibility.PUBLIC, published=True
        )
        for _ in range(rows):
            sample = RockSampleFactory(dataset=dataset)
            XRFMeasurementFactory(dataset=dataset, sample=sample)
        return project

    @pytest.mark.slow
    def test_the_tabs_and_the_overview_cost_the_same_queries_at_one_row_and_at_three(
        self, client
    ):
        small, large = self.project_of(1), self.project_of(3)

        for kind in ("samples", "measurements"):
            assert query_count(client, project_address(small, kind)) == query_count(
                client, project_address(large, kind)
            ), kind
        assert query_count(client, small.get_absolute_url()) == query_count(
            client, large.get_absolute_url()
        )


def contributor_address(contributor, kind, type_model=None):
    """Return the address of a contributor's tab, or of one type beneath it."""
    kwargs = {"uuid": contributor.uuid}
    if type_model is None:
        return reverse(f"contributor:{kind}", kwargs=kwargs)
    slug = registry.get_for_model(type_model).get_slug()
    return reverse(f"contributor:{kind}", kwargs={**kwargs, "type": slug})


def credit(contributor, record):
    """Credit a contributor on a record, a person at the view level as the Contributors tab does."""
    level = None if isinstance(contributor, Organization) else ContributionLevel.VIEW
    ContributionFactory(content_object=record, contributor=contributor, level=level)


def released_dataset(project=None):
    """Return a published public dataset, in the project when one is given."""
    return DatasetFactory(project=project, visibility=Visibility.PUBLIC, published=True)


@pytest.fixture
def credited():
    """A person credited on a project, on a dataset in another project and on one sample.

    The project holds a released dataset of two rocks and an XRF run on the first, and an
    unpublished dataset of one rock. The other project holds the credited dataset of three
    rocks and a sibling of two. A third dataset holds the credited sample, its sibling and an
    XRF run on the credited sample made by someone else. The credited dataset also holds an
    XRF run on a rock of a private dataset. One rock of the first project is credited directly
    too.
    """
    person = PersonFactory()
    project = ProjectFactory(visibility=Visibility.PUBLIC)
    first = released_dataset(project)
    unpublished = DatasetFactory(
        project=project, visibility=Visibility.PUBLIC, published=False
    )
    first_rocks = RockSampleFactory.create_batch(2, dataset=first)
    first_run = XRFMeasurementFactory(dataset=first, sample=first_rocks[0])
    RockSampleFactory(dataset=unpublished)
    credit(person, project)
    credit(person, first_rocks[0])

    other = ProjectFactory(visibility=Visibility.PUBLIC)
    own = released_dataset(other)
    sibling = released_dataset(other)
    own_rocks = RockSampleFactory.create_batch(3, dataset=own)
    sibling_rocks = RockSampleFactory.create_batch(2, dataset=sibling)
    credit(person, own)
    private = DatasetFactory(visibility=Visibility.PRIVATE, published=False)
    behind = RockSampleFactory(dataset=private)
    behind_run = XRFMeasurementFactory(dataset=own, sample=behind)

    holder = released_dataset()
    picked, left = RockSampleFactory.create_batch(2, dataset=holder)
    credit(person, picked)
    others_run = XRFMeasurementFactory(dataset=holder, sample=picked)
    person.samples_listed = [*first_rocks, *own_rocks, picked]
    person.samples_unlisted = [*sibling_rocks, left]
    person.runs_listed = [first_run, behind_run]
    person.runs_unlisted = [others_run]
    person.held = {"first": first, "own": own}
    return person


class TestContributorRecords:
    def test_a_person_lists_the_records_credited_directly_or_beneath_a_credit_once_each(
        self, client, credited
    ):
        response = client.get(contributor_address(credited, "samples"))

        assert response.status_code == 200
        pks = [r.pk for r in listed(response)]
        assert sorted(pks) == sorted(r.pk for r in credited.samples_listed)
        assert not set(pks) & {r.pk for r in credited.samples_unlisted}

    def test_credit_on_a_sample_brings_in_no_one_elses_measurements_of_it(
        self, client, credited
    ):
        response = client.get(contributor_address(credited, "measurements"))

        pks = {r.pk for r in listed(response)}
        assert pks == {r.pk for r in credited.runs_listed}
        assert not pks & {r.pk for r in credited.runs_unlisted}

    def test_a_measurement_released_with_an_unreleased_sample_is_listed_with_a_dash(
        self, client, credited
    ):
        response = client.get(contributor_address(credited, "measurements"))

        run = credited.runs_listed[1]
        assert run.pk in {r.pk for r in listed(response)}
        drawn = cell(response, run, "sample")
        assert "href" not in drawn
        assert run.sample.name not in drawn

    def test_each_rows_dataset_is_linked_where_it_opens(self, client, credited):
        response = client.get(contributor_address(credited, "samples"))

        row = next(
            r for r in listed(response) if r.dataset_id == credited.held["own"].pk
        )
        assert f'href="{credited.held["own"].get_absolute_url()}"' in cell(
            response, row, "dataset"
        )

    def test_an_organization_lists_the_records_of_a_project_it_owns_and_not_its_members(
        self, client
    ):
        organization = OrganizationFactory()
        owned = ProjectFactory(visibility=Visibility.PUBLIC, owner=organization)
        inside = released_dataset(owned)
        mine = RockSampleFactory.create_batch(2, dataset=inside)
        member = PersonFactory()
        AffiliationFactory(person=member, organization=organization)
        elsewhere = released_dataset()
        RockSampleFactory.create_batch(2, dataset=elsewhere)
        credit(member, elsewhere)

        response = client.get(contributor_address(organization, "samples"))

        assert response.status_code == 200
        assert {r.pk for r in listed(response)} == {r.pk for r in mine}


class TestContributorViewer:
    @pytest.fixture
    def hidden(self):
        """A person credited on a private and an unpublished public dataset."""
        person = PersonFactory()
        private = DatasetFactory(visibility=Visibility.PRIVATE, published=False)
        unpublished = DatasetFactory(visibility=Visibility.PUBLIC, published=False)
        person.hidden = {}
        for name, dataset in (
            ("private", private),
            ("unpublished", unpublished),
        ):
            credit(person, dataset)
            sample = RockSampleFactory(dataset=dataset)
            XRFMeasurementFactory(dataset=dataset, sample=sample)
            person.hidden[name] = dataset
        return person

    @staticmethod
    def offered_datasets(response, user):
        """Return the datasets the page's dataset filter offers the request's user."""
        field = response.context["filter"].filters["dataset"].field
        view = field.view_class.for_scope(field.scope)()
        return set(view.offered(user, owner=field.owner_pk))

    def test_anyone_else_sees_none_of_them_in_rows_totals_types_or_choices(
        self, client, hidden
    ):
        client.force_login(team_member(hidden.hidden["private"]))

        for kind in ("samples", "measurements"):
            response = client.get(contributor_address(hidden, kind))

            assert listed(response) == [], kind
            assert {e["count"] for e in response.context["type_entries"]} == {0}, kind
            page = response.content.decode()
            assert not any(d.name in page for d in hidden.hidden.values()), kind

    def test_a_released_dataset_in_a_private_project_is_listed_to_anyone_else(
        self, client
    ):
        person = PersonFactory()
        project = ProjectFactory(visibility=Visibility.PRIVATE)
        walled = DatasetFactory(
            project=project, visibility=Visibility.PUBLIC, published=True
        )
        credit(person, walled)
        sample = RockSampleFactory(dataset=walled)
        run = XRFMeasurementFactory(dataset=walled, sample=sample)

        for kind, record in (("samples", sample), ("measurements", run)):
            response = client.get(contributor_address(person, kind))

            assert [r.pk for r in listed(response)] == [record.pk], kind
            page = response.content.decode()
            assert project.get_absolute_url() not in page, kind

    def test_the_filter_choices_of_someone_elses_page_hold_none_of_them(
        self, client, hidden
    ):
        released = released_dataset()
        XRFMeasurementFactory(
            dataset=released, sample=RockSampleFactory(dataset=released)
        )
        credit(hidden, released)

        response = client.get(contributor_address(hidden, "measurements"))

        filters = response.context["filter"].filters
        assert filters["dataset"].field.scope == "public"
        assert filters["dataset"].field.owner_pk is None
        user = response.wsgi_request.user
        datasets = self.offered_datasets(response, user)
        assert released in datasets
        assert hidden.hidden["private"] not in datasets
        field = filters["sample"].field
        samples = set(field.view_class.for_scope(field.scope)().offered(user))
        assert not samples & set(
            Sample.all_objects.filter(dataset__in=hidden.hidden.values())
        )

    def test_the_person_sees_them_and_their_choices_include_them(self, client, hidden):
        client.force_login(hidden)

        for kind in ("samples", "measurements"):
            response = client.get(contributor_address(hidden, kind))

            assert response.context["record_state"] == "listed", kind
            assert {r.dataset_id for r in listed(response)} == {
                d.pk for d in hidden.hidden.values()
            }, kind
            assert sum(e["count"] for e in response.context["type_entries"]) == 2, kind

    def test_the_persons_own_filters_offer_their_records(self, client, hidden):
        client.force_login(hidden)

        response = client.get(contributor_address(hidden, "measurements"))

        field = response.context["filter"].filters["dataset"].field
        assert field.owner_pk == hidden.pk
        assert set(hidden.hidden.values()) <= self.offered_datasets(response, hidden)

    def test_an_organization_shows_none_of_them_even_to_a_member_of_the_dataset(
        self, client
    ):
        organization = OrganizationFactory()
        private = DatasetFactory(visibility=Visibility.PRIVATE, published=False)
        RockSampleFactory(dataset=private)
        credit(organization, private)
        client.force_login(team_member(private, ContributionLevel.MANAGE))

        response = client.get(contributor_address(organization, "samples"))

        assert response.status_code == 200
        assert listed(response) == []

    @pytest.mark.parametrize("kind", ["samples", "measurements"])
    def test_a_contributor_with_nothing_the_viewer_may_see_lists_nothing(
        self, client, kind
    ):
        person = PersonFactory()

        response = client.get(contributor_address(person, kind))

        assert response.status_code == 200
        assert listed(response) == []
        assert {e["count"] for e in response.context["type_entries"]} == {0}


class TestContributorRecordQueries:
    @staticmethod
    def person_of(rows):
        person = PersonFactory()
        dataset = released_dataset()
        credit(person, dataset)
        for _ in range(rows):
            sample = RockSampleFactory(dataset=dataset)
            XRFMeasurementFactory(dataset=dataset, sample=sample)
        return person

    @pytest.mark.slow
    def test_the_tabs_cost_the_same_queries_at_one_row_and_at_three(self, client):
        small, large = self.person_of(1), self.person_of(3)

        for kind in ("samples", "measurements"):
            assert query_count(client, contributor_address(small, kind)) == query_count(
                client, contributor_address(large, kind)
            ), kind


def sample_address(sample):
    """Return the address of a sample's Measurements tab."""
    return reverse("sample:measurements", kwargs={"uuid": sample.uuid})


def sections(response):
    """Return each listed type's model and the records its table's page lists."""
    return [
        (s["type"].model, [row.record for row in s["table"].page.object_list])
        for s in response.context["sections"]
    ]


class TestSampleMeasurements:
    @pytest.fixture
    def rock(self):
        """A published rock with three XRF and two ICP-MS runs in its own dataset."""
        dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
        rock = RockSampleFactory(dataset=dataset)
        XRFMeasurementFactory.create_batch(3, dataset=dataset, sample=rock)
        ICP_MS_MeasurementFactory.create_batch(2, dataset=dataset, sample=rock)
        return rock

    def test_every_type_is_listed_in_its_own_table_on_one_page_most_numerous_first(
        self, client, rock
    ):
        other_rock = RockSampleFactory(dataset=rock.dataset)
        XRFMeasurementFactory(dataset=rock.dataset, sample=other_rock)

        response = client.get(sample_address(rock))

        assert response.status_code == 200
        listed_types = sections(response)
        assert [model for model, _ in listed_types] == [
            XRFMeasurement,
            ICP_MS_Measurement,
        ]
        assert [len(rows) for _, rows in listed_types] == [3, 2]
        assert all(row.sample_id == rock.pk for _, rows in listed_types for row in rows)
        # A generated table class is built afresh on each call: compare by name.
        assert [type(s["table"]).__name__ for s in response.context["sections"]] == [
            registry.get_for_model(XRFMeasurement).get_table_class().__name__,
            registry.get_for_model(ICP_MS_Measurement).get_table_class().__name__,
        ]

    def test_a_measurement_in_another_dataset_is_listed_and_its_row_links_that_dataset(
        self, client, rock
    ):
        other = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
        borrowed = XRFMeasurementFactory(dataset=other, sample=rock)

        response = client.get(sample_address(rock))

        table = response.context["sections"][0]["table"]
        row = next(r for r in table.page.object_list if r.record.pk == borrowed.pk)
        assert f'href="{other.get_absolute_url()}"' in str(row.get_cell("dataset_name"))
        assert list(table.sequence)[:2] == ["name", "dataset_name"]
        assert "sample" not in table.columns.names()

    def test_each_measurement_is_listed_by_its_own_dataset_never_the_samples(
        self, client
    ):
        own = DatasetFactory(visibility=Visibility.PRIVATE)
        rock = RockSampleFactory(dataset=own)
        released = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
        closed = DatasetFactory(visibility=Visibility.PRIVATE)
        shown = XRFMeasurementFactory(dataset=released, sample=rock)
        XRFMeasurementFactory(dataset=closed, sample=rock)
        ICP_MS_MeasurementFactory(dataset=closed, sample=rock)
        client.force_login(team_member(own))

        response = client.get(sample_address(rock))

        assert sections(response) == [(XRFMeasurement, [shown])]

    def test_the_tab_opens_for_exactly_the_viewers_the_overview_opens_for(self, client):
        waiting = DatasetFactory(visibility=Visibility.PUBLIC, published=False)
        rock = RockSampleFactory(dataset=waiting)
        XRFMeasurementFactory(dataset=waiting, sample=rock)

        assert client.get(rock.get_absolute_url()).status_code == 404
        assert client.get(sample_address(rock)).status_code == 404
        client.force_login(team_member(waiting))
        assert client.get(rock.get_absolute_url()).status_code == 200
        assert client.get(sample_address(rock)).status_code == 200

    def test_a_sample_with_nothing_the_viewer_may_see_has_the_tab_and_says_it_is_empty(
        self, client
    ):
        dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
        rock = RockSampleFactory(dataset=dataset)
        XRFMeasurementFactory(
            dataset=DatasetFactory(visibility=Visibility.PRIVATE), sample=rock
        )

        overview = client.get(rock.get_absolute_url())
        response = client.get(sample_address(rock))

        page = BeautifulSoup(overview.content, "html.parser")
        assert sample_address(rock) in {
            a["href"] for a in page.find_all("a", href=True)
        }
        assert response.status_code == 200
        assert response.context["sections"] == []

    def test_each_table_pages_on_its_own(self, client, rock, monkeypatch):
        # Three XRF and two ICP-MS runs: at two rows a page only XRF has a second.
        monkeypatch.setattr(SampleMeasurements, "paginate_by", 2)
        icp = registry.get_for_model(ICP_MS_Measurement).get_slug()
        xrf = registry.get_for_model(XRFMeasurement).get_slug()

        response = client.get(sample_address(rock), {f"{xrf}-page": 2})

        tables = {s["type"].model: s["table"] for s in response.context["sections"]}
        assert tables[XRFMeasurement].page.number == 2
        assert len(tables[XRFMeasurement].page.object_list) == 1
        assert tables[ICP_MS_Measurement].page.number == 1
        assert tables[ICP_MS_Measurement].prefixed_page_field == f"{icp}-page"

    def test_each_tables_pager_moves_only_that_table(self, client, rock, monkeypatch):
        monkeypatch.setattr(SampleMeasurements, "paginate_by", 2)
        xrf = registry.get_for_model(XRFMeasurement).get_slug()

        response = client.get(sample_address(rock))

        page = BeautifulSoup(response.content, "html.parser")
        section = page.find("h2", id=f"type-{xrf}").find_parent("section")
        pages = {
            a["href"] for a in section.find_all("a", href=True) if "page" in a["href"]
        }
        assert f"?{xrf}-page=2" in pages
        assert not [
            a
            for a in page.find_all("a", href=True)
            if "page=" in a["href"] and a.find_parent("section") is not section
        ]

    def test_a_table_that_leaves_out_the_name_column_is_still_listed(
        self, client, rock, monkeypatch
    ):
        class Nameless(MeasurementTable):
            class Meta(MeasurementTable.Meta):
                model = XRFMeasurement
                exclude = ["name"]

        held = registry.get_for_model(XRFMeasurement)
        monkeypatch.setattr(type(held), "get_table_class", lambda self: Nameless)

        response = client.get(sample_address(rock))

        assert response.status_code == 200

    def test_measurements_of_an_unregistered_type_are_listed_in_the_base_table(
        self, client, rock, monkeypatch
    ):
        held = {m: c for m, c in registry._registry.items() if m is not XRFMeasurement}
        monkeypatch.setattr(registry, "_registry", held)

        response = client.get(sample_address(rock))

        tables = [type(s["table"]) for s in response.context["sections"]]
        assert response.status_code == 200
        assert MeasurementTable in tables
        assert [len(rows) for _, rows in sections(response)] == [2, 3]

    def test_the_tab_costs_the_same_queries_at_one_row_and_at_three(self, client):
        def count(rows):
            dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
            rock = RockSampleFactory(dataset=dataset)
            XRFMeasurementFactory.create_batch(rows, dataset=dataset, sample=rock)
            ICP_MS_MeasurementFactory.create_batch(rows, dataset=dataset, sample=rock)
            return query_count(client, sample_address(rock))

        assert count(1) == count(3)
