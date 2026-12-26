"""The loans addon does what the framework guides say it does."""

import pytest
from django.urls import reverse as django_reverse
from loans.models import Loan
from loans.plugins import Loans
from sediments.factories import SedimentSampleFactory
from sediments.models import SedimentSample

from fairdm import plugins
from fairdm.contrib.contributors.choices import ContributionLevel
from fairdm.contrib.contributors.services.crediting import Crediting
from fairdm.contrib.plugins.checks import PluginRegistrationError
from fairdm.core.sample.models import Sample
from fairdm.factories import DatasetFactory, PersonFactory, ProjectFactory
from fairdm.plugins import Plugin, reverse
from fairdm.utils.choices import Visibility
from fairdm.views import FairDMTemplateView


@pytest.fixture
def sample():
    """A sediment sample in a published dataset, which everyone may see."""
    project = ProjectFactory(visibility=Visibility.PUBLIC)
    dataset = DatasetFactory(
        project=project, visibility=Visibility.PUBLIC, published=True
    )
    return SedimentSampleFactory(dataset=dataset, core_number="C-14")


def on_team(record, level):
    """A person credited on ``record`` at ``level``."""
    person = PersonFactory()
    crediting = Crediting(record)
    contribution = crediting.add(person)
    if level != ContributionLevel.VIEW:
        crediting.update(contribution, roles=[], level=level)
    return person


def test_the_tab_and_its_pages_are_registered_on_every_sample():
    assert Loans in [
        plugin for plugin, _ in plugins.registry.get_plugins_for_model(Sample)
    ]


@pytest.mark.django_db
def test_the_pages_have_the_addresses_and_names_the_guide_gives(sample):
    loan = Loan.objects.create(
        sample=sample, borrower=PersonFactory(), purpose="Pollen"
    )
    base = f"/samples/{sample.uuid}/loans/"

    assert reverse(sample, "loans") == base
    assert django_reverse("sample:loans", kwargs={"uuid": sample.uuid}) == base
    assert reverse(sample, "loans-loan-request") == f"{base}request/"
    assert (
        reverse(sample, "loans-loan-decision", pk=loan.pk) == f"{base}{loan.pk}/decide/"
    )


@pytest.mark.django_db
def test_the_team_sees_the_tab_and_the_loans(client, sample):
    Loan.objects.create(
        sample=sample, borrower=PersonFactory(name="Ada Byron"), purpose="Pollen"
    )
    client.force_login(on_team(sample, ContributionLevel.VIEW))

    overview = client.get(sample.get_absolute_url())
    page = client.get(reverse(sample, "loans"))

    assert reverse(sample, "loans") in overview.text
    assert page.status_code == 200
    # The record comes to the plugin as its own type.
    assert type(page.context["base_object"]) is SedimentSample
    # Named after the model, so the view finds it with no setting.
    assert page.context["list_item_template"] == "loans/loan_list_item.html"
    assert "Ada Byron" in page.text
    assert "Pollen" in page.text
    assert ">Requested</span>" in page.text
    # Only someone who may edit the sample is offered the decision.
    assert "/decide/" not in page.text


@pytest.mark.django_db
def test_the_tab_comes_after_the_tabs_fairdm_gives_a_sample(client, sample):
    client.force_login(on_team(sample, ContributionLevel.VIEW))

    overview = client.get(sample.get_absolute_url()).text
    tabs = ["contributors", "measurements", "loans"]
    positions = [
        overview.index(f'href="/samples/{sample.uuid}/{tab}/"') for tab in tabs
    ]
    orders = {
        plugin.get_name(): options.get("order", 0)
        for plugin, options in plugins.registry.get_plugins_for_model(Sample)
        if options.get("menu", True)
    }

    assert positions == sorted(positions)
    assert orders == {
        "overview": 0,
        "contribution-list": 150,
        "measurements": 400,
        "loans": 500,
    }


@pytest.mark.django_db
def test_a_sample_nobody_has_asked_for_says_so(client, sample):
    client.force_login(on_team(sample, ContributionLevel.VIEW))

    page = client.get(reverse(sample, "loans"))

    assert "Nobody has asked to borrow this sample" in page.text


@pytest.mark.django_db
def test_someone_off_the_team_has_no_tab_and_is_refused_the_page(client, sample):
    client.force_login(PersonFactory())

    overview = client.get(sample.get_absolute_url())
    page = client.get(reverse(sample, "loans"))

    assert overview.status_code == 200
    assert reverse(sample, "loans") not in overview.text
    assert page.status_code == 403


@pytest.mark.django_db
def test_a_visitor_is_sent_to_sign_in(client, sample):
    response = client.get(reverse(sample, "loans"))

    assert response.status_code == 302
    assert response["Location"].startswith("/account-center/login/")


@pytest.mark.django_db
def test_a_private_sample_is_not_found_whatever_the_tab_says(client):
    sample = SedimentSampleFactory()  # in a private dataset
    client.force_login(PersonFactory())

    assert client.get(reverse(sample, "loans")).status_code == 404
    assert client.get(reverse(sample, "loans-loan-request")).status_code == 404


@pytest.mark.django_db
def test_anyone_signed_in_may_ask_to_borrow_the_sample(client, sample):
    person = PersonFactory()
    client.force_login(person)

    form = client.get(reverse(sample, "loans-loan-request"))
    response = client.post(reverse(sample, "loans-loan-request"), {"purpose": "Pollen"})

    # FairDM's create view draws the form, so the addon needs no template for it.
    assert form.status_code == 200
    assert 'name="purpose"' in form.text
    assert response.status_code == 302
    assert response["Location"] == sample.get_absolute_url()
    loan = Loan.objects.get()
    assert (loan.sample.pk, loan.borrower, loan.status) == (
        sample.pk,
        person,
        "requested",
    )


@pytest.mark.django_db
def test_an_editor_decides_and_returns_to_the_tab(client, sample):
    loan = Loan.objects.create(
        sample=sample, borrower=PersonFactory(), purpose="Pollen"
    )
    client.force_login(on_team(sample, ContributionLevel.EDIT))

    page = client.get(reverse(sample, "loans"))
    response = client.post(
        reverse(sample, "loans-loan-decision", pk=loan.pk), {"status": "approved"}
    )

    assert f"/{loan.pk}/decide/" in page.text
    assert response.status_code == 302
    assert response["Location"] == reverse(sample, "loans")
    loan.refresh_from_db()
    assert loan.status == "approved"


@pytest.mark.django_db
def test_a_viewer_on_the_team_may_not_decide(client, sample):
    loan = Loan.objects.create(
        sample=sample, borrower=PersonFactory(), purpose="Pollen"
    )
    client.force_login(on_team(sample, ContributionLevel.VIEW))

    response = client.get(reverse(sample, "loans-loan-decision", pk=loan.pk))

    assert response.status_code == 403


@pytest.mark.django_db
def test_a_loan_of_another_sample_is_not_found(client, sample):
    other = Loan.objects.create(
        sample=SedimentSampleFactory(dataset=sample.dataset),
        borrower=PersonFactory(),
        purpose="Pollen",
    )
    client.force_login(on_team(sample, ContributionLevel.EDIT))

    assert (
        client.get(reverse(sample, "loans-loan-decision", pk=other.pk)).status_code
        == 404
    )


def test_a_second_plugin_with_a_taken_name_is_refused_when_its_module_is_imported():
    with pytest.raises(PluginRegistrationError) as refused:

        @plugins.register(Sample)
        class Measurements(Plugin, FairDMTemplateView):
            pass

    error = type(refused.value)
    assert f"{error.__module__}.{error.__name__}" == (
        "fairdm.contrib.plugins.checks.PluginRegistrationError"
    )
    assert str(refused.value) == (
        "Measurements registered against Sample: "
        "fairdm.contrib.collections.plugins.Measurements already uses the name "
        "'measurements'"
    )
