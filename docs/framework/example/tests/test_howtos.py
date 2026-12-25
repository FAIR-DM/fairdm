"""The how-to guides' claims hold: each value they quote and each result they promise."""

import contextlib
import copy
import importlib.util
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import pytest
import requests
from cores.forms import RepositoryForm
from cores.metadata import SEDIMENT_METADATA
from cores.people import import_people
from cores.roles import CORE_LIBRARIAN, install_core_librarian_role
from cores.transforms import DirectoryTransform
from django.apps import apps
from django.contrib.auth.models import Group
from django.contrib.gis.geos import Point
from django.core.cache.backends.locmem import LocMemCache
from django.db.models.signals import post_migrate
from django.test import Client, RequestFactory
from django.urls import reverse
from portal.access import may_hold_tokens
from rest_framework.test import APIClient
from rest_framework.throttling import SimpleRateThrottle
from sediments.factories import SedimentSampleFactory
from sediments.models import SedimentSample

from fairdm.api.schema import TypeDescription
from fairdm.contrib.contributors.models import ContributorIdentifier, Organization
from fairdm.contrib.contributors.models import Person as PersonModel
from fairdm.contrib.contributors.services.registries import Orcid
from fairdm.contrib.contributors.tasks import sync_contributor_identifier
from fairdm.contrib.contributors.utils.transforms import (
    BaseTransform,
    ORCIDTransform,
    RORTransform,
)
from fairdm.core.vocabularies import ORCID, ROR
from fairdm.factories import (
    DatasetFactory,
    OrganizationFactory,
    PersonFactory,
    ProjectFactory,
)
from fairdm.portal_roles import PortalRoles
from fairdm.utils.choices import Visibility

PORTAL = Path(__file__).resolve().parents[1] / "portal"
CONTROL_ROOM_APPS = {
    "dj_control_room_base",
    "dj_redis_panel",
    "dj_cache_panel",
    "dj_celery_panel",
    "dj_control_room",
    "dj_urls_panel",
    "dj_signals_panel",
}


def run_snippet(name, *names):
    """Run a settings snippet of the example portal on copies of the settings it changes.

    Returns the namespace the snippet ran in, as a settings module would be after
    ``fairdm.setup()``.
    """
    from django.conf import settings

    namespace = {}
    for key in dir(settings):
        if key.isupper():
            value = getattr(settings, key)
            try:
                namespace[key] = copy.deepcopy(value)
            except (
                TypeError
            ):  # a setting that holds a stream or a lock is not one a snippet edits
                namespace[key] = value
    exec((PORTAL / f"{name}.py").read_text(), namespace)  # noqa: S102
    return namespace


@pytest.fixture
def counting_cache(monkeypatch):
    """A cache that keeps the throttles' counts, which the test settings' cache does not."""
    cache = LocMemCache("howto-throttle", {})
    cache.clear()
    monkeypatch.setattr(SimpleRateThrottle, "cache", cache)
    yield cache
    cache.clear()


@pytest.fixture
def sample():
    project = ProjectFactory(visibility=Visibility.PUBLIC)
    dataset = DatasetFactory(
        project=project, visibility=Visibility.PUBLIC, published=True
    )
    return SedimentSampleFactory(dataset=dataset, core_number="C-14")


# A portal role of your own


@pytest.mark.django_db
def test_the_role_is_installed_whenever_the_portal_migrates():
    Group.objects.filter(name="Core Librarian").delete()

    config = apps.get_app_config("cores")
    post_migrate.send(
        sender=config,
        app_config=config,
        verbosity=0,
        interactive=False,
        using="default",
    )

    group = Group.objects.get(name="Core Librarian")
    assert {
        f"{p.content_type.app_label}.{p.codename}" for p in group.permissions.all()
    } == {"loans.view_loan", "loans.change_loan"}


@pytest.mark.django_db
def test_installing_again_puts_back_what_was_removed_and_keeps_the_members():
    install_core_librarian_role()
    group = Group.objects.get(name="Core Librarian")
    member = PersonFactory()
    member.groups.add(group)
    group.permissions.clear()

    install_core_librarian_role()

    assert group.permissions.count() == 2
    assert list(group.user_set.all()) == [member]


@pytest.mark.django_db
def test_a_member_holds_the_role_and_its_permissions_but_only_model_wide(sample):
    install_core_librarian_role()
    librarian = PersonFactory()
    librarian.groups.add(Group.objects.get(name="Core Librarian"))
    outsider = PersonFactory()

    assert PortalRoles.is_held_by(librarian, CORE_LIBRARIAN)
    assert not PortalRoles.is_held_by(outsider, CORE_LIBRARIAN)
    assert librarian.has_perm("loans.change_loan")
    assert not librarian.has_perm("sample.change_sample", sample)
    assert not PortalRoles.reaches_every_record(librarian, "loans.change_loan")


@pytest.mark.django_db
def test_a_role_of_your_own_is_not_one_of_the_shipped_roles():
    assert "Core Librarian" not in PortalRoles.shipped_names()
    assert "Core Librarian" not in PortalRoles.rights_carrying()


@pytest.mark.django_db
def test_reconcile_restores_a_shipped_role_and_leaves_a_role_of_your_own_alone():
    PortalRoles.reconcile()
    install_core_librarian_role()
    curator = Group.objects.get(name=PortalRoles.COMMUNITY_MANAGER.name)
    curator.permissions.clear()
    own = Group.objects.get(name="Core Librarian")
    before = set(own.permissions.values_list("pk", flat=True))

    PortalRoles.reconcile()

    assert curator.permissions.count() == len(PortalRoles.COMMUNITY_MANAGER.permissions)
    assert set(own.permissions.values_list("pk", flat=True)) == before


# The control room


def staff(*groups, superuser=False):
    person = PersonFactory(is_staff=True, is_superuser=superuser)
    for name in groups:
        person.groups.add(Group.objects.get_or_create(name=name)[0])
    return person


def asks(panel_config, person, scope):
    request = RequestFactory().get("/")
    request.user = person
    return panel_config.has_permission(request, scope)


@pytest.mark.django_db
def test_by_default_only_a_superuser_opens_a_panel():
    from dj_cache_panel.conf import panel_config

    assert asks(panel_config, staff(superuser=True), "cache_list")
    assert not asks(panel_config, staff("Portal Administrator"), "cache_list")


@pytest.mark.django_db
def test_a_group_opens_one_panel_when_its_members_are_staff(settings):
    from dj_cache_panel.conf import panel_config

    settings.DJ_CACHE_PANEL_SETTINGS = run_snippet("control_room_group")[
        "DJ_CACHE_PANEL_SETTINGS"
    ]
    plain_member = PersonFactory(is_staff=False)
    plain_member.groups.add(Group.objects.get_or_create(name="Portal Administrator")[0])

    assert asks(panel_config, staff("Portal Administrator"), "cache_list")
    assert asks(panel_config, staff(superuser=True), "cache_list")
    assert not asks(panel_config, staff("Data Curator"), "cache_list")
    assert not asks(panel_config, plain_member, "cache_list")


def test_the_dashboard_and_the_other_panels_stay_limited_to_superusers(settings):
    run_snippet("control_room_group")

    assert settings.DJ_CONTROL_ROOM_SETTINGS == {"REQUIRE_SUPERUSER": True}
    assert settings.DJ_REDIS_PANEL_SETTINGS["REQUIRE_SUPERUSER"] is True
    assert settings.DJ_CELERY_PANEL_SETTINGS == {"REQUIRE_SUPERUSER": True}


def test_the_redis_panel_starts_read_only_and_editing_is_turned_on_key_by_key():
    control_room = importlib.util.find_spec("fairdm.conf.settings.control_room")

    cache = {"default": {"LOCATION": "redis://redis:6379/0"}}
    started = {"INSTALLED_APPS": [], "CACHES": cache}
    exec(Path(control_room.origin).read_text(), started)  # noqa: S102
    assert started["DJ_REDIS_PANEL_SETTINGS"] == {
        "REQUIRE_SUPERUSER": True,
        "INSTANCES": {"default": {"url": "redis://redis:6379/0"}},
    }

    namespace = {"CACHES": cache}
    exec((PORTAL / "redis_editing.py").read_text(), namespace)  # noqa: S102

    assert namespace["DJ_REDIS_PANEL_SETTINGS"]["INSTANCES"]["default"] == {
        "url": "redis://redis:6379/0",
        "features": {
            "ALLOW_KEY_EDIT": True,
            "ALLOW_KEY_DELETE": False,
            "ALLOW_TTL_UPDATE": False,
        },
    }


def test_taking_the_control_room_apps_out_removes_only_them(settings):
    before = list(settings.INSTALLED_APPS)
    assert {"dj_control_room", "dj_redis_panel", "dj_cache_panel"} <= set(before)

    after = run_snippet("no_control_room")["INSTALLED_APPS"]

    assert "fairdm" in after
    removed = {app for app in before if app not in after}
    assert {
        "dj_control_room_base",
        "dj_redis_panel",
        "dj_cache_panel",
        "dj_celery_panel",
        "dj_control_room",
    } <= removed
    assert removed <= {*CONTROL_ROOM_APPS}


def test_the_url_panel_sends_no_requests_by_default(settings):
    assert settings.DJ_URLS_PANEL_SETTINGS == {
        "REQUIRE_SUPERUSER": True,
        "ENABLE_TESTING": False,
    }
    assert settings.DJ_SIGNALS_PANEL_SETTINGS == {"REQUIRE_SUPERUSER": True}


def test_development_settings_add_the_two_panels_ahead_of_the_dashboard():
    development = importlib.util.find_spec("fairdm.conf.development")

    namespace = {
        "env": lambda name, default=None: default or "",
        "BASE_DIR": Path("."),
        "INSTALLED_APPS": ["fairdm", "dj_control_room"],
        "MIDDLEWARE": [],
        "CACHES": {"default": {"LOCATION": "redis://redis:6379"}},
    }
    with mock.patch("warnings.warn"):
        exec(Path(development.origin).read_text(), namespace)  # noqa: S102

    apps_ = namespace["INSTALLED_APPS"]
    assert apps_.index("dj_urls_panel") < apps_.index("dj_control_room")
    assert apps_.index("dj_signals_panel") < apps_.index("dj_control_room")
    assert namespace["CELERY_TASK_ALWAYS_EAGER"] is True


# The API's limits, sites, tokens and documentation


@pytest.mark.django_db
def test_the_rates_change_and_a_caller_over_one_is_answered_429(
    settings, monkeypatch, counting_cache
):
    rates = settings.REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]
    namespace = run_snippet("rate_limits")
    changed = namespace["REST_FRAMEWORK"]["DEFAULT_THROTTLE_RATES"]

    assert changed["user_day"] == "100000/day"
    assert changed["anon_burst"] == "60/minute"
    assert changed["anon_day"] == rates["anon_day"] == "2000/day"
    for scope, rate in changed.items():
        monkeypatch.setitem(rates, scope, rate)

    client = APIClient()
    answers = [client.get(reverse("api:project-list")) for _ in range(61)]

    assert [a.status_code for a in answers[:60]] == [200] * 60
    assert answers[60].status_code == 429
    assert int(answers[60]["Retry-After"]) > 0


@pytest.mark.django_db
def test_a_rate_of_none_removes_the_limit_and_the_documentation_leaves_it_out(
    settings, monkeypatch, counting_cache
):
    from fairdm.api.schema import ApiDescription

    rates = settings.REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]
    assert "`anon_day`: 2000/day" in ApiDescription().limits()

    namespace = run_snippet("no_daily_limit")
    monkeypatch.setitem(
        rates,
        "anon_day",
        namespace["REST_FRAMEWORK"]["DEFAULT_THROTTLE_RATES"]["anon_day"],
    )

    assert rates["anon_day"] is None
    assert APIClient().get(reverse("api:project-list")).status_code == 200
    assert "anon_day" not in ApiDescription().limits()
    assert "`anon_burst`: 30/minute" in ApiDescription().limits()


@pytest.mark.django_db
def test_only_the_listed_sites_may_read_the_api_from_a_browser(settings, sample):
    assert settings.CORS_ALLOW_ALL_ORIGINS is True
    assert settings.CORS_URLS_REGEX == r"^/api/.*$"
    namespace = run_snippet("allowed_sites")
    settings.CORS_ALLOW_ALL_ORIGINS = namespace["CORS_ALLOW_ALL_ORIGINS"]
    settings.CORS_ALLOWED_ORIGINS = namespace["CORS_ALLOWED_ORIGINS"]
    address = f"/api/v1/samples/sediment-samples/{sample.uuid}/"

    listed = APIClient().get(address, headers={"Origin": "https://cores.example.org"})
    other = APIClient().get(address, headers={"Origin": "https://analysis.example.org"})
    page = APIClient().get("/", headers={"Origin": "https://cores.example.org"})
    script = APIClient().get(address)
    preflight = APIClient().options(
        address,
        headers={
            "Origin": "https://cores.example.org",
            "Access-Control-Request-Method": "GET",
            "Access-Control-Request-Headers": "authorization",
        },
    )

    assert listed["Access-Control-Allow-Origin"] == "https://cores.example.org"
    assert "Access-Control-Allow-Credentials" not in listed
    assert "Access-Control-Allow-Origin" not in other
    assert "Access-Control-Allow-Origin" not in page
    assert script.status_code == 200
    assert "authorization" in preflight["Access-Control-Allow-Headers"].lower()


@pytest.mark.django_db
def test_a_function_decides_who_may_open_the_token_pages(settings):
    namespace = run_snippet("token_access")
    settings.MVP_ACCOUNTS_API_TOKEN_ACCESS = namespace["MVP_ACCOUNTS_API_TOKEN_ACCESS"]
    allowed, refused = PersonFactory(), PersonFactory()
    allowed.groups.add(Group.objects.get_or_create(name="API users")[0])

    assert may_hold_tokens(allowed)
    assert not may_hold_tokens(refused)
    for person, status in ((allowed, 200), (refused, 403)):
        client = Client()
        client.force_login(person)
        for name in ("account_api_tokens", "account_api_token_create"):
            assert client.get(reverse(name)).status_code == status
    assert Client().get(reverse("account_api_tokens")).status_code in (301, 302, 403)


@pytest.mark.django_db
def test_a_path_that_cannot_be_imported_raises_import_error(settings):
    from mvp_accounts.tokens.access import may_use_tokens

    settings.MVP_ACCOUNTS_API_TOKEN_ACCESS = "portal.access.no_such_function"

    with pytest.raises(ImportError):
        may_use_tokens(PersonFactory())


@contextlib.contextmanager
def documentation_settings(values):
    """Run drf-spectacular on ``values`` as the portal's ``SPECTACULAR_SETTINGS``.

    The library reads them once, so the cached attributes are cleared on the way in and out.
    """
    from drf_spectacular.settings import spectacular_settings

    def clear():
        for attribute in list(spectacular_settings._cached_attrs):
            delattr(spectacular_settings, attribute)
        spectacular_settings._cached_attrs.clear()

    previous = spectacular_settings._user_settings
    spectacular_settings._user_settings = values
    clear()
    try:
        yield
    finally:
        spectacular_settings._user_settings = previous
        clear()


@pytest.mark.django_db
def test_the_documentation_shows_the_title_the_version_and_your_words():
    namespace = run_snippet("api_documentation")
    with documentation_settings(namespace["SPECTACULAR_SETTINGS"]):
        response = Client().get(reverse("api:api-schema"), {"format": "json"})
    schema = response.json()

    assert schema["info"]["title"] == "Sediment Cores Portal API"
    assert schema["info"]["version"] == "2.0.0"
    description = schema["info"]["description"]
    assert description.startswith("## Sediment Cores Portal API")
    assert description.index("### Resources") < description.index("### Authentication")
    assert description.index("### Authentication") < description.index("### Limits")
    assert description.index("### Limits") < description.index("### Paging")


def test_the_snippet_assigns_items_and_keeps_the_rest_of_the_dictionary(settings):
    namespace = run_snippet("api_documentation")

    assert set(namespace["SPECTACULAR_SETTINGS"]) == set(settings.SPECTACULAR_SETTINGS)
    assert (
        "fairdm.api.schema.describe_api"
        in namespace["SPECTACULAR_SETTINGS"]["POSTPROCESSING_HOOKS"]
    )


def test_the_title_setting_of_fairdm_is_only_a_default(settings):
    settings.FAIRDM_API_TITLE = "Changed afterwards"

    assert settings.SPECTACULAR_SETTINGS["TITLE"] != "Changed afterwards"


def test_a_type_s_registration_appears_where_the_page_says():
    stub = SimpleNamespace(
        model=SedimentSample, metadata=SEDIMENT_METADATA, description=""
    )
    description = TypeDescription(stub)

    assert (
        description.summary() == "A slice of a sediment core, cut at a recorded depth."
    )
    listed = description.list_description()
    assert "**Authority:** Sediment Core Working Group (SCWG)" in listed
    assert (
        "**Citation:** Sediment Core Working Group (2026). Core sampling protocol. "
        "DOI: 10.1234/cores" in listed
    )
    assert "**Keywords:** sediment, core, stratigraphy" in listed
    assert description.repository() == {
        "url": "https://github.com/example/sediment-cores",
        "description": "Repository",
    }
    assert "Maintainer" not in listed
    assert "maintainer@example.org" not in listed
    assert str(description.action_title("list")) == "sediment samples: list"
    assert description.title == "sediment sample"


@pytest.mark.django_db
def test_the_registered_type_is_described_in_the_schema():
    schema = Client().get(reverse("api:api-schema"), {"format": "json"}).json()

    operation = schema["paths"]["/api/v1/samples/sediment-samples/"]["get"]
    assert operation["summary"] == "sediment samples: list"
    assert "**Authority:** Sediment Core Working Group" in operation["description"]
    record = schema["components"]["schemas"]["SedimentSample"]
    assert record["title"] == "sediment sample"
    assert record["description"].startswith("A slice of a sediment core")


# People


def orcid_body(given="Josiah", family="Carberry"):
    return {
        "orcid-identifier": {"path": "0000-0002-1825-0097"},
        "person": {
            "name": {
                "given-names": {"value": given},
                "family-name": {"value": family},
                "credit-name": None,
            },
            "biography": {"content": "Studies lake sediments."},
            "researcher-urls": {
                "researcher-url": [{"url": {"value": "https://example.org/carberry"}}]
            },
        },
        "activities-summary": {"employments": {"affiliation-group": []}},
    }


def answering(*bodies):
    """A stand-in for ``requests.get`` that answers each address from ``bodies``."""

    def get(address, **kwargs):
        for iD, body in bodies:
            if iD in address:
                response = mock.Mock(status_code=200)
                response.json.return_value = body
                return response
        return mock.Mock(status_code=404)

    return get


@pytest.fixture
def no_registry_cache(settings):
    settings.CACHES = {
        "default": {"BACKEND": "django.core.cache.backends.dummy.DummyCache"}
    }


@pytest.mark.django_db
def test_a_file_of_orcid_ids_makes_ghost_profiles_and_leaves_known_people_alone(
    tmp_path, no_registry_cache
):
    claimed = PersonFactory(name="Ada Byron", is_claimed=True)
    claimed.identifiers.create(type_id=ORCID, value="0000-0003-1234-5678")
    path = tmp_path / "orcids.csv"
    path.write_text(
        "orcid_id\n0000-0002-1825-0097\n0000-0003-1234-5678\n0000-0001-0000-0000\n"
    )
    get = answering(
        ("0000-0002-1825-0097", orcid_body()),
        ("0000-0003-1234-5678", orcid_body("Ada", "Byron")),
    )

    with mock.patch("requests.get", get):
        outcomes = import_people(path)

    assert outcomes == [
        ("0000-0002-1825-0097", "created"),
        ("0000-0003-1234-5678", "kept"),
        ("0000-0001-0000-0000", "not found"),
    ]
    ghost = ContributorIdentifier.objects.get(
        type_id=ORCID, value="0000-0002-1825-0097"
    ).related.get_real_instance()
    assert ghost.name == "Josiah Carberry"
    assert (ghost.email, ghost.is_claimed, ghost.is_active) == (None, False, True)
    assert not ghost.has_usable_password()
    assert ghost in PersonModel.objects.ghost()
    claimed.refresh_from_db()
    assert claimed.is_claimed


@pytest.mark.django_db
def test_a_registry_that_cannot_be_reached_is_reported_and_the_file_goes_on(
    tmp_path, no_registry_cache
):
    path = tmp_path / "orcids.csv"
    path.write_text("orcid_id\n0000-0002-1825-0097\n")

    with mock.patch("requests.get", side_effect=requests.ConnectionError):
        assert import_people(path) == [("0000-0002-1825-0097", "unavailable")]


def test_the_orcid_id_alone_or_its_address_is_read():
    assert Orcid().identifier_in("0000-0002-1825-0097") == "0000-0002-1825-0097"
    assert (
        Orcid().identifier_in("https://orcid.org/0000-0002-1825-0097")
        == "0000-0002-1825-0097"
    )
    assert Orcid().identifier_in("not an iD") is None


@pytest.mark.django_db
def test_a_new_identifier_queues_a_sync_when_the_transaction_commits(
    django_capture_on_commit_callbacks,
):
    person = PersonFactory()
    with (
        mock.patch(
            "fairdm.contrib.contributors.tasks.sync_contributor_identifier.delay"
        ) as delay,
        django_capture_on_commit_callbacks(execute=True),
    ):
        identifier = person.identifiers.create(
            type_id=ORCID, value="0000-0002-1825-0097"
        )

    delay.assert_called_once_with(identifier.pk)


@pytest.mark.django_db
def test_a_sync_run_by_hand_fills_a_blank_name_and_dates_the_profile():
    person = PersonFactory()
    PersonModel.objects.filter(pk=person.pk).update(name="")
    identifier = person.identifiers.create(type_id=ORCID, value="0000-0002-1825-0097")

    with mock.patch(
        "fairdm.contrib.contributors.services.registries.fetch_record",
        return_value=orcid_body(),
    ):
        assert sync_contributor_identifier(identifier.pk) is True

    profile = identifier.related.get_real_instance()
    profile.refresh_from_db()
    assert profile.name == "Josiah Carberry"
    assert profile.sync_status == "succeeded"
    assert profile.last_synced is not None
    assert profile.synced_data["orcid-identifier"]["path"] == "0000-0002-1825-0097"


@pytest.mark.django_db
def test_a_sync_that_finds_no_record_returns_false_and_says_why():
    person = PersonFactory(name="Josiah Carberry")
    identifier = person.identifiers.create(type_id=ORCID, value="0000-0002-1825-0097")

    with mock.patch(
        "fairdm.contrib.contributors.services.registries.fetch_record",
        return_value=None,
    ):
        assert sync_contributor_identifier(identifier.pk) is False

    person.refresh_from_db()
    assert person.sync_status == "failed"
    assert person.sync_error == "ORCID has no record 0000-0002-1825-0097."


@pytest.mark.django_db
def test_a_network_error_in_a_sync_run_by_hand_is_raised():
    person = PersonFactory()
    identifier = person.identifiers.create(type_id=ORCID, value="0000-0002-1825-0097")

    with (
        mock.patch(
            "fairdm.contrib.contributors.services.registries.fetch_record",
            side_effect=requests.ConnectionError("down"),
        ),
        pytest.raises(requests.RequestException),
    ):
        sync_contributor_identifier(identifier.pk)

    person.refresh_from_db()
    assert person.sync_status == "failed"


@pytest.mark.django_db
def test_a_ror_sync_run_by_hand_places_the_organization():
    organization = OrganizationFactory(name="Karlsruhe Institute")
    identifier = organization.identifiers.create(type_id=ROR, value="04aj4c181")
    record = {
        "id": "https://ror.org/04aj4c181",
        "names": [{"value": "Karlsruhe Institute", "types": ["ror_display"]}],
        "locations": [
            {
                "geonames_details": {
                    "name": "Karlsruhe",
                    "country_code": "DE",
                    "lat": 49.0094,
                    "lng": 8.4115,
                }
            }
        ],
    }

    with mock.patch(
        "fairdm.contrib.contributors.services.registries.fetch_record",
        return_value=record,
    ) as fetch:
        assert sync_contributor_identifier(identifier.pk) is True

    assert fetch.call_args.args[0] == "https://api.ror.org/v2/organizations/04aj4c181"
    organization.refresh_from_db()
    assert (organization.city, str(organization.country)) == ("Karlsruhe", "DE")
    assert (organization.lon, organization.lat) == (8.4115, 49.0094)


@pytest.mark.django_db
def test_the_transform_rewrites_the_profile_and_force_fetches_again():
    person = PersonFactory(name="J. Carberry", profile="Edited in the portal.")
    person.identifiers.create(type_id=ORCID, value="0000-0002-1825-0097")
    person.record_fetch({})
    person.save()

    with (
        mock.patch(
            "fairdm.contrib.contributors.utils.transforms.fetch_record",
            return_value=orcid_body(),
            create=True,
        ),
        mock.patch(
            "fairdm.contrib.contributors.services.registries.fetch_record",
            return_value=orcid_body(),
        ) as fetch,
    ):
        _same, created = ORCIDTransform.update_or_create("0000-0002-1825-0097")
        assert fetch.call_count == 0
        again, created_again = ORCIDTransform.update_or_create(
            "0000-0002-1825-0097", force=True
        )

    assert (created, created_again) == (False, False)
    assert fetch.call_count == 1
    again.refresh_from_db()
    assert (again.name, again.profile) == (
        "Josiah Carberry",
        "Studies lake sediments.",
    )


@pytest.mark.django_db
def test_the_transform_blanks_a_biography_that_orcid_leaves_blank():
    person = PersonFactory(profile="Edited in the portal.")
    person.identifiers.create(type_id=ORCID, value="0000-0002-1825-0097")
    body = orcid_body()
    body["person"]["biography"] = None

    with mock.patch(
        "fairdm.contrib.contributors.services.registries.fetch_record",
        return_value=body,
    ):
        again, _created = ORCIDTransform.update_or_create(
            "0000-0002-1825-0097", force=True
        )

    again.refresh_from_db()
    assert again.profile == ""


@pytest.mark.django_db
def test_the_ror_transform_creates_the_organization_when_nothing_holds_the_id():
    record = {
        "id": "https://ror.org/04aj4c181",
        "names": [{"value": "Karlsruhe Institute", "types": ["ror_display"]}],
    }

    with mock.patch(
        "fairdm.contrib.contributors.services.registries.fetch_record",
        return_value=record,
    ):
        organization, created = RORTransform.update_or_create("04aj4c181", force=True)

    assert created is True
    assert organization.name == "Karlsruhe Institute"


# A place


@pytest.mark.django_db
def test_the_form_asks_for_a_point_and_keeps_it():
    organization = OrganizationFactory(name="Core Repository")
    form = RepositoryForm(
        {
            "name": "Core Repository",
            "location_first": "49.0094",
            "location_second": "8.4115",
        },
        instance=organization,
    )

    assert form.is_valid(), form.errors
    form.save()
    organization.refresh_from_db()
    assert (organization.lon, organization.lat) == (8.4115, 49.0094)
    assert form.fields["location"].label == "Coordinates"


@pytest.mark.django_db
def test_both_coordinates_empty_give_no_point_and_one_alone_is_refused():
    organization = OrganizationFactory(name="Core Repository")
    organization.location = Point(8.4115, 49.0094, srid=4326)
    organization.save()

    empty = RepositoryForm(
        {"name": "Core Repository", "location_first": "", "location_second": ""},
        instance=organization,
    )
    one = RepositoryForm(
        {"name": "Core Repository", "location_first": "49.0094", "location_second": ""},
        instance=organization,
    )

    assert empty.is_valid()
    empty.save()
    organization.refresh_from_db()
    assert organization.location is None
    assert not one.is_valid()
    assert one.errors["location"] == ["Enter both coordinates, or neither."]


@pytest.mark.django_db
def test_a_point_is_assigned_from_code_and_each_organization_holds_its_own():
    first = OrganizationFactory(name="First")
    second = OrganizationFactory(name="Second")
    first.location = Point(8.4115, 49.0094, srid=4326)
    first.save()
    second.location = Point(8.4115, 49.0094, srid=4326)
    second.save()

    first.location = Point(8.5417, 47.3769, srid=4326)
    first.save()
    second.refresh_from_db()

    assert (second.lon, second.lat) == (8.4115, 49.0094)


@pytest.mark.django_db
def test_the_page_of_an_organization_shows_a_map_only_when_it_has_a_point():
    placed = OrganizationFactory(name="Placed Repository")
    placed.location = Point(8.4115, 49.0094, srid=4326)
    placed.save()
    unplaced = OrganizationFactory(name="Unplaced Repository")

    shown = Client().get(placed.get_absolute_url())
    absent = Client().get(unplaced.get_absolute_url())

    assert "Map of where Placed Repository is based" in shown.content.decode()
    assert "Map of where Unplaced Repository is based" not in absent.content.decode()


@pytest.mark.django_db
def test_an_organization_from_ror_without_a_place_keeps_the_point_it_had():
    organization = OrganizationFactory(name="Karlsruhe Institute")
    organization.location = Point(8.4115, 49.0094, srid=4326)
    organization.save()

    RORTransform().import_location({"id": "https://ror.org/04aj4c181"}, organization)

    assert (organization.lon, organization.lat) == (8.4115, 49.0094)


# A transform


@pytest.mark.django_db
def test_a_person_made_by_the_transform_has_an_unusable_password():
    person = DirectoryTransform().import_data({"kind": "person", "title": "Ada"})

    assert isinstance(person, PersonModel)
    assert not person.has_usable_password()


@pytest.mark.django_db
def test_a_fetched_record_is_kept_dated_and_marked_succeeded():
    person = PersonFactory()

    person.record_fetch({"title": "Ada"})
    person.save()
    person.refresh_from_db()

    assert person.synced_data == {"title": "Ada"}
    assert person.last_synced is not None
    assert person.sync_status == "succeeded"


@pytest.mark.django_db
def test_an_organization_survives_the_round_trip_too():
    data = {
        "kind": "organization",
        "title": "Karlsruhe Institute",
        "websites": ["https://example.org"],
    }

    organization = DirectoryTransform().import_data(data)

    assert isinstance(organization, Organization)
    assert DirectoryTransform().export(organization) == data


@pytest.mark.django_db
def test_import_updates_the_instance_it_is_given_and_saves_only_when_asked():
    person = PersonFactory(name="Ada")

    DirectoryTransform().import_data(
        {"kind": "person", "title": "Ada Lovelace"}, instance=person, save=False
    )
    person.refresh_from_db()
    assert person.name == "Ada"

    DirectoryTransform().import_data(
        {"kind": "person", "title": "Ada Lovelace"}, instance=person
    )
    person.refresh_from_db()
    assert person.name == "Ada Lovelace"


def test_validate_checks_the_data_is_a_dict_with_a_title():
    transform = DirectoryTransform()

    assert BaseTransform().validate({}) is True
    assert BaseTransform().validate([]) is False
    assert transform.validate({"title": "Ada"}) is True
    assert transform.validate({}) is False


def test_dictget_reads_a_path_and_gives_the_default_for_a_missing_one():
    data = {"person": {"names": [{"given": "John"}]}}

    assert BaseTransform().dictget(data, ["person", "names", 0, "given"]) == "John"
    assert BaseTransform().dictget(data, ["person", "other"], "none") == "none"


@pytest.mark.django_db
def test_a_value_is_unique_across_identifiers_and_a_contributor_holds_one_of_each_type():
    from django.core.exceptions import ValidationError

    first = DirectoryTransform().import_data(
        {"kind": "person", "title": "Ada", "orcid": "0000-0003-1234-5678"}
    )
    second = DirectoryTransform().import_data({"kind": "person", "title": "Grace"})

    with pytest.raises(Exception):  # noqa: B017 - the database refuses the value
        ContributorIdentifier.objects.create(
            type_id=ORCID, value="0000-0003-1234-5678", related=second
        )
    other = ContributorIdentifier(
        type_id=ORCID, value="0000-0001-0000-0000", related=first
    )
    with pytest.raises(ValidationError):
        other.full_clean()


@pytest.mark.django_db
def test_a_person_without_an_orcid_exports_the_three_keys_the_page_shows():
    person = DirectoryTransform().import_data(
        {"kind": "person", "title": "Ada Lovelace", "websites": ["https://example.org"]}
    )

    assert DirectoryTransform().export(person) == {
        "kind": "person",
        "title": "Ada Lovelace",
        "websites": ["https://example.org"],
    }


@pytest.mark.django_db
def test_every_limit_set_to_none_is_reported_as_no_limit(settings, monkeypatch):
    from fairdm.api.schema import ApiDescription

    for scope in list(settings.REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]):
        monkeypatch.setitem(
            settings.REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"], scope, None
        )

    assert "The portal sets no limit on requests." in ApiDescription().limits()


def test_the_description_hook_runs_after_the_enum_hook(settings):
    hooks = settings.SPECTACULAR_SETTINGS["POSTPROCESSING_HOOKS"]

    assert hooks.index("drf_spectacular.hooks.postprocess_schema_enums") < hooks.index(
        "fairdm.api.schema.describe_api"
    )


@pytest.mark.django_db
def test_a_superuser_whose_staff_flag_is_cleared_is_refused_by_a_panel():
    from dj_cache_panel.conf import panel_config

    unstaffed = PersonFactory(is_superuser=True, is_staff=False)

    assert not asks(panel_config, unstaffed, "cache_list")
