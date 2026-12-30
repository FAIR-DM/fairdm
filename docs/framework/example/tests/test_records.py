"""The records guide says what the code does."""

import pytest
from actstream.models import Action
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.db.models import RestrictedError
from loans.models import Loan
from loans.queries import requests_a_viewer_may_see
from sediments.factories import GrainSizeMeasurementFactory, SedimentSampleFactory
from sediments.models import GrainSizeMeasurement, SedimentSample

from fairdm.contrib.activity.lines import PANEL_LINES, ActivityLines
from fairdm.contributors.choices import ContributionLevel
from fairdm.contributors.services.crediting import Crediting
from fairdm.core.dataset.models import Dataset
from fairdm.core.measurement.models import Measurement
from fairdm.core.project.models import Project
from fairdm.core.sample.models import Sample, SampleRelation
from fairdm.factories import DatasetFactory, PersonFactory, ProjectFactory
from fairdm.utils.choices import Visibility
from fairdm.views.permalink import get_permalink


@pytest.fixture
def dataset():
    project = ProjectFactory(visibility=Visibility.PUBLIC)
    return DatasetFactory(project=project, visibility=Visibility.PUBLIC, published=True)


@pytest.fixture
def core(dataset):
    return SedimentSampleFactory(dataset=dataset, core_number="C-14")


@pytest.mark.django_db
def test_each_record_has_a_prefixed_portal_id(core, dataset):
    measurement = GrainSizeMeasurementFactory(dataset=dataset, sample=core)

    ids = [dataset.project.uuid, dataset.uuid, core.uuid, measurement.uuid]

    assert [i[0] for i in ids] == ["p", "d", "s", "m"]
    assert {len(i) for i in ids} == {23}


@pytest.mark.django_db
def test_the_records_reach_each_other_through_their_related_names(core, dataset):
    measurement = GrainSizeMeasurementFactory(dataset=dataset, sample=core)

    assert list(dataset.project.datasets.all()) == [dataset]
    assert list(dataset.samples.all()) == [core]
    assert list(dataset.measurements.all()) == [measurement]
    assert list(core.measurements.all()) == [measurement]


@pytest.mark.django_db
def test_a_query_on_the_base_returns_each_record_as_its_own_type(core, dataset):
    measurement = GrainSizeMeasurementFactory(dataset=dataset, sample=core)

    assert type(Sample.all_objects.get(pk=core.pk)) is SedimentSample
    assert type(Measurement.all_objects.get(pk=measurement.pk)) is GrainSizeMeasurement
    assert type(core.get_non_polymorphic_instance()) is Sample
    assert Sample.type_of is Sample
    assert SedimentSample.type_of is Sample


@pytest.mark.django_db
def test_a_base_sample_or_measurement_cannot_be_saved(dataset):
    with pytest.raises(ValidationError) as refused:
        Sample.all_objects.create(name="Core", dataset=dataset)

    assert refused.value.messages == [
        "Cannot create base Sample instances directly. Please use a specific "
        "sample type subclass."
    ]


@pytest.mark.django_db
def test_a_sample_with_measurements_cannot_be_deleted_alone(core, dataset):
    GrainSizeMeasurementFactory(dataset=dataset, sample=core)

    with pytest.raises(RestrictedError):
        core.delete()


@pytest.mark.django_db
def test_deleting_the_dataset_takes_its_samples_and_measurements(core, dataset):
    GrainSizeMeasurementFactory(dataset=dataset, sample=core)
    Dataset.all_objects.filter(pk=dataset.pk).update(published=False)
    dataset.refresh_from_db()

    dataset.delete()

    assert not Sample.all_objects.filter(pk=core.pk).exists()
    assert not Measurement.all_objects.exists()


@pytest.mark.django_db
def test_the_default_dataset_manager_leaves_out_private_datasets(dataset):
    private = DatasetFactory(visibility=Visibility.PRIVATE)

    assert set(Dataset.objects.all()) == {dataset}
    assert set(Dataset.all_objects.all()) == {dataset, private}
    assert Dataset._default_manager is Dataset.objects


@pytest.mark.django_db
def test_publication_is_a_method_and_not_a_default():
    published = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
    held_back = DatasetFactory(visibility=Visibility.PUBLIC, published=False)
    quiet = SedimentSampleFactory(dataset=published)
    other = SedimentSampleFactory(dataset=held_back)

    assert set(Sample.all_objects.all()) == {quiet, other}
    assert set(Sample.all_objects.published()) == {quiet}
    assert set(Dataset.all_objects.published()) == {published}


@pytest.mark.django_db
def test_a_private_project_does_not_hide_what_is_public_beneath_it():
    hidden = ProjectFactory(visibility=Visibility.PRIVATE)
    dataset = DatasetFactory(
        project=hidden, visibility=Visibility.PUBLIC, published=True
    )
    sample = SedimentSampleFactory(dataset=dataset)

    assert dataset in Dataset.objects.all()
    assert dataset in Dataset.objects.released()
    assert sample in Sample.all_objects.released()
    assert sample in Sample.all_objects.visible_to(None)
    assert hidden not in Project.objects.all()


@pytest.mark.django_db
def test_chaining_a_queryset_method_keeps_the_polymorphic_type(core):
    samples = Sample.all_objects.with_related().with_metadata().filter(pk=core.pk)

    assert [type(s) for s in samples] == [SedimentSample]


@pytest.mark.django_db
def test_a_subsample_is_recorded_from_child_to_parent(core, dataset):
    section = SedimentSampleFactory(dataset=dataset, core_number="C-14-A")
    piece = SedimentSampleFactory(dataset=dataset, core_number="C-14-A1")
    SampleRelation.objects.create(source=section, target=core, type="child_of")
    SampleRelation.objects.create(source=piece, target=section, type="child_of")

    assert list(core.get_children()) == [section]
    assert list(section.get_parents()) == [core]
    assert set(core.get_descendants()) == {section, piece}
    assert set(core.get_descendants(depth=1)) == {section}
    assert set(piece.get_ancestors(depth=2)) == {section, core}
    assert list(Sample.all_objects.by_relationship(related_to=core)) == [section]
    assert set(Sample.all_objects.by_relationship(relationship_type="child_of")) == {
        core,
        section,
        piece,
    }
    assert all(type(s) is SedimentSample for s in core.get_descendants())


@pytest.mark.django_db
def test_a_relationship_refuses_itself_its_reverse_and_a_second_copy(core, dataset):
    section = SedimentSampleFactory(dataset=dataset)
    SampleRelation.objects.create(source=section, target=core, type="child_of")

    with pytest.raises(ValidationError, match="Sample cannot relate to itself"):
        SampleRelation.objects.create(source=core, target=core, type="child_of")
    with pytest.raises(ValidationError):
        SampleRelation.objects.create(source=core, target=section, type="child_of")
    with pytest.raises(IntegrityError):
        SampleRelation.objects.create(source=section, target=core, type="child_of")
    assert [t for t, _ in SampleRelation.RELATION_TYPES] == ["child_of"]


@pytest.mark.django_db
def test_requests_are_listed_for_the_samples_the_viewer_may_see(core):
    hidden = SedimentSampleFactory(dataset=DatasetFactory())  # a private dataset
    borrower = PersonFactory()
    shown = Loan.objects.create(sample=core, borrower=borrower, purpose="Pollen")
    Loan.objects.create(sample=hidden, borrower=borrower, purpose="Pollen")

    assert list(requests_a_viewer_may_see(borrower, PersonFactory())) == [shown]
    assert list(requests_a_viewer_may_see(borrower, None)) == [shown]


@pytest.mark.django_db
def test_a_permalink_is_the_portal_id_at_the_root(client, dataset, core):
    assert get_permalink(dataset) == f"/{dataset.uuid}/"
    from django.test import RequestFactory

    request = RequestFactory().get("/", HTTP_HOST="portal.example.org")
    assert (
        get_permalink(dataset, request) == f"http://portal.example.org/{dataset.uuid}/"
    )

    response = client.get(f"/{core.uuid}/?tab=x")

    assert response.status_code == 302
    assert response["Location"] == f"/samples/{core.uuid}/?tab=x"


@pytest.mark.django_db
def test_an_unknown_portal_id_is_not_found(client):
    response = client.get("/s" + "a" * 22 + "/", follow=True)

    assert response.redirect_chain == [("/samples/saaaaaaaaaaaaaaaaaaaaaa/", 302)]
    assert response.status_code == 404


@pytest.mark.django_db
def test_a_dataset_is_recorded_as_edited_published_and_joined():
    dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=False)
    Action.objects.all().delete()

    dataset.name = "Lake cores, second season"
    dataset.save()
    dataset.published = True
    dataset.save()
    person = PersonFactory()
    Crediting(dataset).add(person)

    actions = Action.objects.filter(actor_object_id=str(dataset.pk))
    assert set(Action.objects.values_list("verb", flat=True)) >= {
        "edited",
        "published",
        "joined",
    }
    assert not Action.objects.filter(public=True).exists()
    assert actions.exists()


@pytest.mark.django_db
def test_a_visibility_change_alone_is_not_an_edit():
    dataset = DatasetFactory(visibility=Visibility.PRIVATE)
    Action.objects.all().delete()

    dataset.visibility = Visibility.PUBLIC
    dataset.save()

    assert not Action.objects.filter(verb="edited").exists()


@pytest.mark.django_db
def test_the_panel_shows_eight_lines_and_the_lines_follow_the_viewer(dataset):
    team = PersonFactory()
    crediting = Crediting(dataset)
    crediting.update(crediting.add(team), roles=[], level=ContributionLevel.VIEW)

    lines = ActivityLines(dataset, team)

    assert PANEL_LINES == 8
    assert len(lines) >= 1
    assert lines[:1][0].kind == "dataset"


@pytest.mark.django_db
def test_the_permalink_tag_gives_the_absolute_link_and_the_ids_name_their_overview(
    dataset,
):
    from django.template import Context, Template
    from django.test import RequestFactory

    from fairdm.views.permalink import OVERVIEW_URL_NAMES

    request = RequestFactory().get("/", HTTP_HOST="portal.example.org")
    template = Template("{% load fairdm %}{% permalink record as link %}{{ link }}")

    rendered = template.render(Context({"request": request, "record": dataset}))

    assert rendered == f"http://portal.example.org/{dataset.uuid}/"
    assert set(OVERVIEW_URL_NAMES) == set("pdsmc")


@pytest.mark.django_db
def test_add_contributor_credits_through_crediting(dataset):
    person = PersonFactory()

    contribution = dataset.add_contributor(person)

    assert dataset.is_contributor(person)
    assert contribution.level == ContributionLevel.VIEW
