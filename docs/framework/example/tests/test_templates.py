"""The templates guide's claims hold: the components exist, the blocks are there, the panel works."""

import copy
from pathlib import Path

import pytest
from django.conf import settings
from django.contrib.auth.models import Group
from django.core.exceptions import ImproperlyConfigured
from django.template import Context, Template
from django.template.loader import get_template
from django.template.loader_tags import BlockNode
from django.test import RequestFactory, override_settings
from loans.models import Loan
from loans.waiting import waiting_for
from portal.views import PortalTeamView
from sediments.factories import SedimentSampleFactory
from sediments.models import GrainSizeMeasurement, SedimentSample
from sediments.tables import GrainSizeMeasurementTable

from fairdm.contributors.choices import ContributionLevel
from fairdm.contributors.services.crediting import Crediting
from fairdm.core.sample.config import BaseSampleConfiguration
from fairdm.core.vocabularies import DESCRIPTION_TYPES
from fairdm.factories import (
    DatasetDescriptionFactory,
    DatasetFactory,
    PersonFactory,
    ProjectFactory,
)
from fairdm.portal_roles import PortalRoles
from fairdm.registry import registry
from fairdm.utils.choices import Visibility
from fairdm.utils.markdown import markdownify

PORTAL = Path(__file__).resolve().parents[1] / "portal" / "templates"


@pytest.fixture
def portal_templates():
    """Put the portal's own templates ahead of every app's, as a portal's templates directory is."""
    templates = copy.deepcopy(settings.TEMPLATES)
    templates[0]["DIRS"] = [PORTAL, *templates[0]["DIRS"]]
    with override_settings(TEMPLATES=templates):
        yield


@pytest.fixture
def sample():
    """A sediment sample in a published dataset."""
    project = ProjectFactory(visibility=Visibility.PUBLIC)
    dataset = DatasetFactory(
        project=project, visibility=Visibility.PUBLIC, published=True
    )
    return SedimentSampleFactory(dataset=dataset, name="Core C-14", core_number="C-14")


def on_team(record, level):
    """A person credited on ``record`` at ``level``."""
    person = PersonFactory()
    crediting = Crediting(record)
    contribution = crediting.add(person)
    if level != ContributionLevel.VIEW:
        crediting.update(contribution, roles=[], level=level)
    return person


def block_names(name):
    """The names of the blocks a page template declares itself."""
    template = get_template(name).template
    return {node.name for node in template.nodelist.get_nodes_by_type(BlockNode)}


# Components


@pytest.mark.parametrize(
    "component",
    [
        "cotton/overview/panel.html",
        "cotton/overview/row.html",
        "cotton/dashboard/organizations.html",
        "cotton/contributor/item.html",
        "cotton/more_link.html",
        "cotton/card/index.html",
        "cotton/card/body.html",
        "cotton/card/footer.html",
        "cotton/badge.html",
        "cotton/button.html",
    ],
)
def test_every_component_the_guide_names_is_shipped_with_a_header_comment(component):
    template = get_template(component).template

    assert "@description" in template.source


def test_the_loans_panel_is_a_component_of_the_addon_with_the_same_header():
    template = get_template("cotton/loans/waiting.html").template

    assert "@description" in template.source
    assert "@prop loans:list" in template.source


# The page templates


def test_a_page_template_has_the_blocks_the_guide_lists():
    assert {
        "page.header",
        "page.side",
        "page.title",
        "page.eyebrow",
        "page.heading",
        "page.lead",
        "page.info",
        "page.actions",
        "page.content",
        "page.footer",
    } <= block_names("page_view.html")


def test_the_list_form_and_detail_templates_add_these_blocks():
    assert {
        "page.toolbar",
        "page.filters",
        "page.controls",
        "page.refinements",
        "page.summary",
        "page.results",
        "page.empty",
        "page.pagination",
    } <= block_names("list_view.html")
    assert {"before_form", "formset", "actions", "after_form"} <= block_names(
        "form_view.html"
    )
    assert "page.content" in block_names("detail_view.html")


def test_the_dashboard_has_a_block_for_each_place():
    assert {
        "dashboard.getting_started",
        "dashboard.start",
        "dashboard.pick_up",
        "dashboard.attention",
        "dashboard.roles",
        "dashboard.work",
        "dashboard.in_use",
        "dashboard.main_end",
        "dashboard.news",
        "dashboard.this_month",
        "dashboard.organizations",
        "dashboard.people",
        "dashboard.tools",
        "dashboard.side_end",
    } <= block_names("fairdm/dashboard.html")


# The loans panel


@pytest.mark.django_db
def test_a_person_is_waited_for_on_the_loans_of_the_samples_they_may_edit(sample):
    editor = on_team(sample, ContributionLevel.EDIT)
    viewer = on_team(sample, ContributionLevel.VIEW)
    stranger = PersonFactory()
    other = SedimentSampleFactory(dataset=DatasetFactory())
    asked = Loan.objects.create(sample=sample, borrower=stranger, purpose="Pollen")
    Loan.objects.create(
        sample=sample,
        borrower=stranger,
        purpose="Done",
        status=Loan.Status.APPROVED,
    )
    Loan.objects.create(sample=other, borrower=stranger, purpose="Elsewhere")

    assert list(waiting_for(editor)) == [asked]
    assert list(waiting_for(viewer)) == []
    assert list(waiting_for(stranger)) == []


@pytest.mark.django_db
def test_a_visitor_is_waited_for_on_nothing(sample):
    Loan.objects.create(sample=sample, borrower=PersonFactory(), purpose="Pollen")

    assert list(waiting_for(None)) == []


@pytest.mark.django_db
def test_the_dashboard_draws_the_panel_in_the_attention_place(
    client, sample, portal_templates
):
    borrower = PersonFactory(name="Ada Byron")
    loan = Loan.objects.create(sample=sample, borrower=borrower, purpose="Pollen")
    client.force_login(on_team(sample, ContributionLevel.EDIT))

    page = client.get("/")

    assert page.status_code == 200
    assert 'data-card="loans-waiting"' in page.text
    assert "Loans to decide" in page.text
    assert "Core C-14" in page.text
    assert "Ada Byron" in page.text
    assert "Pollen" in page.text
    assert f"/samples/{sample.uuid}/loans/{loan.pk}/decide/" in page.text
    # FairDM's own panels are still there, and the new one sits ahead of the work panels.
    assert 'data-card="datasets"' in page.text
    assert page.text.index("loans-waiting") < page.text.index('data-card="datasets"')


@pytest.mark.django_db
def test_the_dashboard_has_no_panel_when_nothing_waits(
    client, sample, portal_templates
):
    client.force_login(on_team(sample, ContributionLevel.EDIT))

    page = client.get("/")

    assert page.status_code == 200
    assert "loans-waiting" not in page.text


@pytest.mark.django_db
def test_the_dashboard_shows_a_viewer_no_requests(client, sample, portal_templates):
    Loan.objects.create(sample=sample, borrower=PersonFactory(), purpose="Pollen")
    client.force_login(on_team(sample, ContributionLevel.VIEW))

    assert "loans-waiting" not in client.get("/").text


@pytest.mark.django_db
def test_without_the_portals_template_the_dashboard_is_fairdms_own(client, sample):
    Loan.objects.create(sample=sample, borrower=PersonFactory(), purpose="Pollen")
    client.force_login(on_team(sample, ContributionLevel.EDIT))

    assert "loans-waiting" not in client.get("/").text


# The team page


@pytest.mark.django_db
def test_the_team_page_draws_each_person_with_the_portals_card(portal_templates):
    person = PersonFactory(name="Grace Hopper")
    PortalRoles.reconcile()
    person.groups.add(Group.objects.get(name=PortalRoles.shipped_names()[0]))
    request = RequestFactory().get("/community/team/")
    request.user = person

    response = PortalTeamView.as_view()(request)
    response.render()

    assert response.context_data["list_item_template"] == "portal/team_member.html"
    assert response.context_data["grid_config"] == {
        "cols": 1,
        "md": 2,
        "lg": 3,
        "gap": 6,
    }
    assert "Grace Hopper" in response.content.decode()


# Markdown


def test_markdown_is_rendered_and_made_safe():
    assert (
        markdownify("**bold** <script>alert(1)</script>")
        == "<p><strong>bold</strong> </p>"
    )


def test_the_filter_marks_clean_html_safe_and_gives_links_a_rel():
    template = Template("{% load fairdm %}{{ text|safe_markdown }}")

    html = template.render(
        Context(
            {
                "text": "[docs](https://example.org) <img src=x onerror=alert(1)> "
                "[bad](javascript:alert(1))"
            }
        )
    )

    assert 'href="https://example.org"' in html
    assert 'rel="noopener noreferrer"' in html
    assert "onerror" not in html
    assert "javascript:" not in html
    assert "<img" not in html


def test_the_filter_gives_the_same_html_as_the_function():
    text = "## Heading\n\nSome *emphasis*."
    template = Template("{% load fairdm %}{{ text|safe_markdown }}")

    assert template.render(Context({"text": text})) == markdownify(text)


def test_no_text_renders_as_nothing():
    assert markdownify(None) == ""


@pytest.mark.django_db
def test_a_loans_purpose_is_rendered_as_markdown(sample):
    loan = Loan.objects.create(
        sample=sample,
        borrower=PersonFactory(),
        purpose="Pollen **counts** <script>alert(1)</script>",
    )
    template = Template(
        '{% load fairdm %}<div class="prose max-w-none">'
        "{{ loan.purpose|safe_markdown }}</div>"
    )

    html = template.render(Context({"loan": loan}))

    assert html == (
        '<div class="prose max-w-none"><p>Pollen <strong>counts</strong> </p></div>'
    )


@pytest.mark.django_db
def test_a_summary_is_plain_text_without_markup():
    dataset = DatasetFactory()
    DatasetDescriptionFactory(
        related=dataset,
        type_id=f"{DESCRIPTION_TYPES}/abstract",
        value="## Background\n\nA core of **fine** silt.",
    )
    template = Template(
        "{% with summary=dataset.get_abstract_summary %}"
        "{% if summary %}<p>{{ summary }}</p>{% endif %}{% endwith %}"
    )

    assert template.render(Context({"dataset": dataset})) == (
        "<p>Background — A core of fine silt.</p>"
    )


@pytest.mark.django_db
def test_a_sample_without_an_abstract_has_an_empty_summary(sample):
    assert sample.get_abstract_summary() == ""


# A generated component


def test_a_type_with_a_field_list_gets_a_generated_table_and_one_with_a_class_gets_it():
    generated = registry.get_for_model(SedimentSample).get_table_class()
    replaced = registry.get_for_model(GrainSizeMeasurement).get_table_class()

    assert generated.__name__ == "SedimentSampleAutogeneratedTable"
    assert list(generated.base_columns) == [
        "id",
        "dataset",
        "name",
        "latitude",
        "longitude",
        "core_number",
        "depth",
        "texture",
    ]
    assert replaced is GrainSizeMeasurementTable


def test_a_field_list_beside_a_class_is_refused():
    class Both(BaseSampleConfiguration):
        model = SedimentSample
        fields = [*BaseSampleConfiguration.fields, "core_number"]
        table_fields = ["name"]
        table_class = GrainSizeMeasurementTable

    with pytest.raises(ImproperlyConfigured) as refused:
        Both()

    assert str(refused.value) == (
        "Both for SedimentSample declares both table_fields and table_class. "
        "Specifying both a field list and a class for the table component is not "
        "permitted, because the field list would have no effect. Remove one of them."
    )


def test_only_secure_links_keep_their_address_and_images_are_dropped():
    assert (
        markdownify("[a](http://example.org)")
        == '<p><a rel="noopener noreferrer">a</a></p>'
    )
    assert markdownify("[a](https://example.org)") == (
        '<p><a href="https://example.org" rel="noopener noreferrer">a</a></p>'
    )
    assert markdownify("![x](https://example.org/a.png)") == "<p></p>"


def test_a_table_survives_the_cleaning():
    assert "<table>" in markdownify("| a |\n|---|\n| b |")


def test_the_cleaning_runs_after_the_extensions():
    assert settings.FAIRDM_MARKDOWN_EXTENSIONS[0] == "markdown.extensions.extra"
    assert settings.ALLOWED_URL_SCHEMES == ["https", "mailto"]
    assert markdownify("<a href='https://e.org' onclick='x()'>a</a>") == (
        '<p><a href="https://e.org" rel="noopener noreferrer">a</a></p>'
    )


@pytest.mark.django_db
def test_holds_level_tells_a_template_whether_to_offer_an_action(sample):
    template = Template(
        "{% load plugin_tags %}{% holds_level 'edit' sample as can_edit %}"
        "{% if can_edit %}Decide{% endif %}"
    )

    def render(person):
        request = RequestFactory().get("/")
        request.user = person
        return template.render(Context({"sample": sample, "request": request}))

    assert render(on_team(sample, ContributionLevel.EDIT)) == "Decide"
    assert render(on_team(sample, ContributionLevel.VIEW)) == ""


def test_the_team_page_keeps_the_name_the_menu_reverses():
    from django.urls import reverse

    assert reverse("team") == "/community/team/"
