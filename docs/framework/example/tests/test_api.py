"""The API guide's claims about the loans endpoint and the API around it hold."""

import pytest
from django.core.exceptions import ImproperlyConfigured
from django.db.models import Q
from django.test import override_settings
from django.urls import reverse
from knox.models import AuthToken
from loans.models import Loan
from rest_framework.serializers import ModelSerializer
from rest_framework.test import APIClient
from sediments.factories import SedimentSampleFactory
from sediments.models import SedimentSample

from fairdm.api.endpoints import generate_viewset, model_to_slug
from fairdm.api.filters import FairDMVisibilityFilter, get_public_filter
from fairdm.api.permissions import FairDMObjectPermissions
from fairdm.api.router import fairdm_api_router
from fairdm.api.serializers import BaseSampleSerializer
from fairdm.contributors.choices import ContributionLevel
from fairdm.contributors.models import Person
from fairdm.contributors.services.crediting import Crediting
from fairdm.factories import DatasetFactory, PersonFactory, ProjectFactory
from fairdm.registry import registry
from fairdm.utils.choices import Visibility


@pytest.fixture
def sample():
    """A sediment sample in a published, public dataset."""
    project = ProjectFactory(visibility=Visibility.PUBLIC)
    dataset = DatasetFactory(
        project=project, visibility=Visibility.PUBLIC, published=True
    )
    return SedimentSampleFactory(dataset=dataset, core_number="C-14")


@pytest.fixture
def loan(sample):
    return Loan.objects.create(
        sample=sample, borrower=PersonFactory(name="Ada Byron"), purpose="Pollen"
    )


def on_team(record, level=ContributionLevel.VIEW):
    person = PersonFactory()
    crediting = Crediting(record)
    contribution = crediting.add(person)
    if level != ContributionLevel.VIEW:
        crediting.update(contribution, roles=[], level=level)
    return person


def signed_in(person):
    client = APIClient()
    client.force_authenticate(person)
    return client


def test_the_router_serves_the_core_records_and_the_loans_the_addon_added():
    prefixes = {entry[0] for entry in fairdm_api_router.registry}

    assert {"projects", "datasets", "people", "organizations", "loans"} <= prefixes
    assert "samples/sediment-samples" in prefixes
    assert "measurements/grain-size-measurements" in prefixes


def test_each_registered_type_has_the_address_and_names_the_guide_gives():
    assert model_to_slug(SedimentSample) == "sediment-samples"
    assert (
        reverse("api:samples-sediment-samples-list")
        == "/api/v1/samples/sediment-samples/"
    )
    assert (
        reverse("api:samples-sediment-samples-detail", kwargs={"uuid": "abc"})
        == "/api/v1/samples/sediment-samples/abc/"
    )
    assert reverse("api:project-list") == "/api/v1/projects/"
    assert reverse("api:api-docs") == "/api/v1/docs/"
    assert reverse("api:api-schema") == "/api/v1/schema/"


def test_a_registered_type_is_served_by_a_generated_viewset():
    config = registry.get_for_model(SedimentSample)
    viewset = generate_viewset(config)

    assert viewset.__name__ == "SedimentSampleViewSet"
    assert viewset.serializer_class.__name__ == "SedimentSampleSerializer"
    assert issubclass(viewset.serializer_class, BaseSampleSerializer)
    assert viewset.registration is config


def test_a_serializer_that_is_not_a_sample_serializer_is_refused():
    config = registry.get_for_model(SedimentSample)
    original = config.get_serializer_class

    class SedimentSampleSerializer(ModelSerializer):
        class Meta:
            model = SedimentSample
            fields = ["core_number"]

    config.get_serializer_class = lambda: SedimentSampleSerializer
    try:
        with pytest.raises(ImproperlyConfigured) as refused:
            generate_viewset(config)
    finally:
        config.get_serializer_class = original

    assert str(refused.value) == (
        "Custom serializer_class 'SedimentSampleSerializer' for a Sample type must "
        "subclass 'fairdm.api.serializers.BaseSampleSerializer'."
    )


@pytest.mark.django_db
def test_the_team_reads_the_loans_of_its_sample(loan):
    client = signed_in(on_team(loan.sample))

    listed = client.get("/api/v1/loans/")
    one = client.get(f"/api/v1/loans/{loan.pk}/")

    assert listed.status_code == 200
    assert set(listed.data) == {"count", "next", "previous", "results"}
    assert listed.data["count"] == 1
    entry = listed.data["results"][0]
    assert list(entry) == [
        "url",
        "id",
        "sample",
        "borrower",
        "purpose",
        "status",
        "requested",
    ]
    assert entry["url"] == f"http://testserver/api/v1/loans/{loan.pk}/"
    assert entry["purpose"] == "Pollen"
    assert entry["status"] == "requested"
    assert entry["sample"] == {
        "uuid": loan.sample.uuid,
        "url": f"http://testserver/api/v1/samples/sediment-samples/{loan.sample.uuid}/",
    }
    assert entry["borrower"]["uuid"] == loan.borrower.uuid
    assert entry["borrower"]["url"].endswith(f"/api/v1/people/{loan.borrower.uuid}/")
    assert one.status_code == 200
    assert one.data == entry


@pytest.mark.django_db
def test_someone_off_the_team_sees_no_loans_of_the_sample(loan):
    stranger = signed_in(PersonFactory())

    assert stranger.get("/api/v1/loans/").data["count"] == 0
    assert stranger.get(f"/api/v1/loans/{loan.pk}/").status_code == 404


@pytest.mark.django_db
def test_the_team_of_one_sample_does_not_see_the_loans_of_another(loan):
    other = SedimentSampleFactory(dataset=loan.sample.dataset, core_number="C-15")
    elsewhere = Loan.objects.create(
        sample=other, borrower=PersonFactory(), purpose="Isotopes"
    )
    client = signed_in(on_team(other))

    assert [row["id"] for row in client.get("/api/v1/loans/").data["results"]] == [
        elsewhere.pk
    ]
    assert client.get(f"/api/v1/loans/{loan.pk}/").status_code == 404


@pytest.mark.django_db
def test_a_visitor_is_answered_401_and_a_token_does_what_its_person_may(loan):
    team_member = on_team(loan.sample)
    token = AuthToken.objects.create(team_member)[1]

    assert APIClient().get("/api/v1/loans/").status_code == 401
    with_token = APIClient().get(
        "/api/v1/loans/", headers={"Authorization": f"Token {token}"}
    )
    assert with_token.status_code == 200
    assert with_token.data["count"] == 1


@pytest.mark.django_db
def test_the_loans_endpoint_reads_only(loan):
    client = signed_in(on_team(loan.sample, ContributionLevel.MANAGE))

    assert client.post("/api/v1/loans/", {}, format="json").status_code == 405
    assert client.delete(f"/api/v1/loans/{loan.pk}/").status_code == 405


@pytest.mark.django_db
def test_the_visibility_filter_names_no_rule_for_a_loan(loan):
    with pytest.raises(ImproperlyConfigured):
        get_public_filter(Loan)
    assert get_public_filter(SedimentSample) != Q()
    assert get_public_filter(Person) == Q()


def test_the_loans_viewset_names_its_own_filter_backends():
    from loans.api import LoanViewSet

    assert FairDMVisibilityFilter not in LoanViewSet.filter_backends


@pytest.mark.django_db
def test_the_default_object_permissions_refuse_the_team_a_loan(loan):
    """Loans are not records, so the level a team holds on the sample counts for nothing."""
    from loans.api import LoanViewSet

    class WithTheDefaultPermissions(LoanViewSet):
        permission_classes = [FairDMObjectPermissions]

    from rest_framework.test import APIRequestFactory, force_authenticate

    request = APIRequestFactory().get("/")
    force_authenticate(request, on_team(loan.sample))
    response = WithTheDefaultPermissions.as_view({"get": "retrieve"})(
        request, pk=loan.pk
    )

    assert response.status_code == 404


@pytest.mark.django_db
def test_the_schema_documents_the_loans_under_their_own_heading(loan):
    schema = APIClient().get("/api/v1/schema/", {"format": "json"}).json()

    assert "/api/v1/loans/" in schema["paths"]
    assert "/api/v1/loans/{id}/" in schema["paths"]
    assert schema["paths"]["/api/v1/loans/"]["get"]["tags"] == ["Loans"]
    assert "post" not in schema["paths"]["/api/v1/loans/"]
    assert "/api/v1/samples/sediment-samples/" in schema["paths"]
    assert APIClient().get("/api/v1/docs/").status_code == 200


@pytest.mark.django_db
def test_the_root_links_to_the_loans():
    root = APIClient().get("/api/v1/")

    assert root.data["loans"] == "http://testserver/api/v1/loans/"
    assert root.data["projects"] == "http://testserver/api/v1/projects/"


@pytest.mark.django_db
def test_a_public_sample_is_readable_by_a_visitor_and_a_private_project_is_not(sample):
    hidden = ProjectFactory(visibility=Visibility.PRIVATE)
    visitor = APIClient()

    public = visitor.get(f"/api/v1/samples/sediment-samples/{sample.uuid}/")
    private = visitor.get(f"/api/v1/projects/{hidden.uuid}/")
    created = visitor.post("/api/v1/projects/", {"name": "New"}, format="json")

    assert public.status_code == 200
    assert private.status_code == 404
    assert created.status_code == 401


@pytest.mark.django_db
def test_a_published_dataset_cannot_be_made_private_through_the_api():
    dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
    client = signed_in(on_team(dataset, ContributionLevel.MANAGE))

    refused = client.patch(
        f"/api/v1/datasets/{dataset.uuid}/",
        {"visibility": Visibility.PRIVATE},
        format="json",
    )

    assert refused.status_code == 400
    assert refused.data["visibility"][0] == (
        "A published dataset stays public: other people may cite it. "
        "Only a granted takedown request can withdraw it."
    )


def test_the_throttles_and_their_rates_are_the_ones_the_guide_lists():
    from django.conf import settings

    from fairdm import throttling

    assert [
        cls.scope
        for cls in (
            throttling.AnonBurstThrottle,
            throttling.AnonDailyThrottle,
            throttling.UserBurstThrottle,
            throttling.UserDailyThrottle,
        )
    ] == ["anon_burst", "anon_day", "user_burst", "user_day"]
    assert settings.REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"] == {
        "anon_burst": "30/minute",
        "anon_day": "2000/day",
        "user_burst": "120/minute",
        "user_day": "20000/day",
        "search_anon_burst": "30/minute",
        "search_panel_anon_burst": "120/minute",
        "search_anon_day": "1000/day",
    }


@pytest.mark.django_db
def test_any_site_may_call_the_api_but_no_other_address_answers_cross_origin(sample):
    api = APIClient().get(
        f"/api/v1/samples/sediment-samples/{sample.uuid}/",
        headers={"Origin": "https://analysis.example.org"},
    )
    page = APIClient().get("/", headers={"Origin": "https://analysis.example.org"})

    assert api["Access-Control-Allow-Origin"] == "*"
    assert "Access-Control-Allow-Origin" not in page
    assert "Access-Control-Allow-Credentials" not in api


@pytest.mark.django_db
def test_a_page_is_as_large_as_the_settings_allow(sample):
    SedimentSampleFactory(dataset=sample.dataset)
    visitor = APIClient()

    with override_settings(FAIRDM_API_MAX_PAGE_SIZE=1):
        page = visitor.get("/api/v1/samples/sediment-samples/", {"page_size": 5})

    assert page.data["count"] == 2
    assert len(page.data["results"]) == 1


@pytest.mark.django_db
def test_a_signed_in_stranger_may_read_a_public_sample_but_not_change_it(sample):
    stranger = signed_in(PersonFactory())
    address = f"/api/v1/samples/sediment-samples/{sample.uuid}/"

    assert stranger.get(address).status_code == 200
    assert stranger.patch(address, {"name": "Taken"}, format="json").status_code == 403
    assert (
        signed_in(on_team(sample, ContributionLevel.EDIT))
        .patch(address, {"name": "Renamed"}, format="json")
        .status_code
        == 200
    )


@pytest.mark.django_db
def test_a_private_record_is_not_found_by_someone_with_no_level_on_it():
    hidden = ProjectFactory(visibility=Visibility.PRIVATE)
    address = f"/api/v1/projects/{hidden.uuid}/"

    assert signed_in(PersonFactory()).get(address).status_code == 404
    assert signed_in(on_team(hidden)).get(address).status_code == 200


@pytest.mark.django_db
def test_a_token_that_does_not_exist_is_answered_401():
    answer = APIClient().get(
        "/api/v1/projects/", headers={"Authorization": "Token nonsense"}
    )

    assert answer.status_code == 401


@pytest.mark.django_db
def test_the_loans_list_is_ordered_as_asked(sample):
    team = on_team(sample)
    first = Loan.objects.create(sample=sample, borrower=PersonFactory(), purpose="A")
    second = Loan.objects.create(
        sample=sample, borrower=PersonFactory(), purpose="B", status="approved"
    )

    by_status = signed_in(team).get("/api/v1/loans/", {"ordering": "-status"})

    assert [row["id"] for row in by_status.data["results"]] == [first.pk, second.pk]


@pytest.mark.django_db
def test_the_endpoint_lets_in_whoever_the_loans_tab_lets_in(loan, rf):
    from loans.access import on_the_team

    dataset_team = on_team(loan.sample.dataset)
    people = {
        "the sample's team": on_team(loan.sample),
        "the dataset's team": dataset_team,
        "a stranger": PersonFactory(),
        "a superuser": PersonFactory(is_superuser=True, is_staff=True),
    }

    for who, person in people.items():
        request = rf.get("/")
        request.user = person
        listed = signed_in(person).get("/api/v1/loans/").data["count"] == 1
        assert listed == on_the_team(request, loan.sample), who
