"""The overview pages guide does what it says."""

import copy
from pathlib import Path

import loans
import pytest
import sediments
from django.conf import settings
from django.contrib.auth.models import AnonymousUser
from django.test import override_settings
from loans.overview import loan_links
from sediments.factories import SedimentSampleFactory

from fairdm import plugins
from fairdm.contrib.contributors.choices import ContributionLevel
from fairdm.contrib.contributors.services.crediting import Crediting
from fairdm.contrib.plugins.checks import PluginRegistrationError
from fairdm.core.plugins import RecordOverviewPlugin, TypedOverviewPlugin
from fairdm.core.sample.models import Sample
from fairdm.core.sample.plugins import Overview
from fairdm.factories import DatasetFactory, PersonFactory, ProjectFactory
from fairdm.plugins import Plugin, reverse
from fairdm.utils.choices import Visibility
from fairdm.views import FairDMTemplateView

PORTAL_TEMPLATE = (
    Path(sediments.__file__).parent
    / "templates"
    / "sediments"
    / "sedimentsample_overview.html"
)
EXTENDS_FAIRDM = '{% extends "sample/sample_overview.html" %}'
EXTENDS_ADDON = '{% extends "loans/sample_overview.html" %}'


@pytest.fixture
def sample():
    """A sediment sample in a published dataset, which everyone may see."""
    project = ProjectFactory(visibility=Visibility.PUBLIC)
    dataset = DatasetFactory(
        project=project, visibility=Visibility.PUBLIC, published=True
    )
    return SedimentSampleFactory(dataset=dataset, core_number="C-14")


@pytest.fixture
def portal_extends_the_addon(tmp_path):
    """The portal's sediment sample template with its one changed line, found first."""
    template = PORTAL_TEMPLATE.read_text()
    assert EXTENDS_FAIRDM in template
    page = tmp_path / "sediments" / "sedimentsample_overview.html"
    page.parent.mkdir()
    page.write_text(template.replace(EXTENDS_FAIRDM, EXTENDS_ADDON))
    templates = copy.deepcopy(settings.TEMPLATES)
    templates[0]["DIRS"] = [tmp_path, *templates[0]["DIRS"]]
    with override_settings(TEMPLATES=templates):
        yield


def on_team(record, level):
    """A person credited on ``record`` at ``level``."""
    person = PersonFactory()
    crediting = Crediting(record)
    contribution = crediting.add(person)
    if level != ContributionLevel.VIEW:
        crediting.update(contribution, roles=[], level=level)
    return person


def test_the_sample_overview_is_the_first_tab_at_the_samples_own_address():
    overview = next(
        (plugin, options)
        for plugin, options in plugins.registry.get_plugins_for_model(Sample)
        if plugin is Overview
    )

    assert issubclass(Overview, TypedOverviewPlugin)
    assert issubclass(TypedOverviewPlugin, RecordOverviewPlugin)
    assert overview[1]["order"] == 0
    assert Overview.url_path is None
    assert Overview.get_name() == "overview"


@pytest.mark.django_db
def test_a_sediment_sample_is_drawn_from_its_own_template_then_the_samples(sample):
    view = Overview()
    view.base_object = sample

    assert view.get_template_names() == [
        "sediments/sedimentsample_overview.html",
        "sample/sample_overview.html",
    ]


def test_an_addon_cannot_register_a_second_overview():
    with pytest.raises(PluginRegistrationError) as refused:

        @plugins.register(Sample)
        class Overview(Plugin, FairDMTemplateView):
            pass

    assert str(refused.value) == (
        "Overview registered against Sample: "
        "fairdm.core.sample.plugins.Overview already uses the name 'overview'"
    )


@pytest.mark.django_db
def test_the_overview_gives_edit_links_to_the_people_who_may_use_them(client, sample):
    client.force_login(on_team(sample, ContributionLevel.EDIT))

    page = client.get(sample.get_absolute_url())

    assert set(page.context["edit"]) == {
        "details",
        "descriptions",
        "keywords",
        "dates",
        "identifiers",
    }
    assert page.context["edit"]["details"] == reverse(sample, "edit")


@pytest.mark.django_db
def test_the_overview_template_has_no_action_until_the_portal_asks_for_it(
    client, sample
):
    client.force_login(PersonFactory())

    page = client.get(sample.get_absolute_url())

    assert "Request a loan" not in page.text


@pytest.mark.django_db
def test_a_signed_in_person_is_offered_the_request(
    client, sample, portal_extends_the_addon
):
    client.force_login(PersonFactory())

    page = client.get(sample.get_absolute_url())
    request_url = f"/samples/{sample.uuid}/loans/request/"

    assert page.status_code == 200
    assert page.templates[0].name == "sediments/sedimentsample_overview.html"
    assert "Request a loan" in page.text
    assert f'href="{request_url}"' in page.text
    assert client.get(request_url).status_code == 200


@pytest.mark.django_db
def test_the_action_sits_beside_the_header_edit(
    client, sample, portal_extends_the_addon
):
    client.force_login(on_team(sample, ContributionLevel.EDIT))

    page = client.get(sample.get_absolute_url()).text

    assert page.index(f'href="{reverse(sample, "edit")}" class="btn btn-sm"') < (
        page.index("Request a loan")
    )


@pytest.mark.django_db
def test_a_visitor_is_not_offered_the_request(client, sample, portal_extends_the_addon):
    page = client.get(sample.get_absolute_url())

    assert page.status_code == 200
    assert "Request a loan" not in page.text
    assert client.get(reverse(sample, "loans-loan-request")).status_code == 302


@pytest.mark.django_db
def test_the_links_are_what_the_request_page_would_admit(rf, sample):
    signed_in = rf.get("/")
    signed_in.user = PersonFactory()
    visitor = rf.get("/")
    visitor.user = AnonymousUser()

    assert loan_links(signed_in, sample) == {
        "request": f"/samples/{sample.uuid}/loans/request/"
    }
    assert loan_links(visitor, sample) == {}


@pytest.mark.django_db
def test_nobody_is_offered_the_request_for_a_sample_they_may_not_see(rf):
    private = SedimentSampleFactory()
    request = rf.get("/")
    request.user = PersonFactory()

    assert loan_links(request, private) == {}


def test_an_addon_is_listed_after_fairdms_own_apps_so_it_cannot_shadow_a_template():
    scope = {"INSTALLED_APPS": ["fairdm", "sediments"]}
    exec((Path(loans.__file__).parent / "fdm_setup.py").read_text(), scope)  # noqa: S102

    assert scope["INSTALLED_APPS"] == ["fairdm", "sediments", "loans"]


def test_the_people_panel_names_six_credits_by_default():
    assert RecordOverviewPlugin.people_named == 6
