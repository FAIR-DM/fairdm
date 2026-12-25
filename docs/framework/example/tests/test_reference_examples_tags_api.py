"""The examples on the template tags, REST API, import, table, block and plugin pages run."""

import re
from pathlib import Path

import pytest
from django.contrib.auth.models import AnonymousUser
from django.template import Context, Template
from django.test import RequestFactory
from reference import rest_api
from sediments.factories import SedimentSampleFactory

from fairdm.contrib.contributors.services.crediting import Crediting
from fairdm.factories import DatasetFactory, PersonFactory

EXAMPLE = Path(__file__).resolve().parents[1]
TAGS = EXAMPLE / "reference" / "templates" / "reference" / "tags.html"
LIBRARIES = "{% load fairdm plugin_tags contributor_tags %}"


def snippets(path):
    """The examples of a template file, by the name on their marker line."""
    parts = re.split(r"^\{# example: ([\w-]+) #\}\n", path.read_text(), flags=re.M)
    return {
        name: body.strip() for name, body in zip(parts[1::2], parts[2::2], strict=True)
    }


def render(example, show="", **context):
    """Render an example, then ``show``, which prints a variable it keeps with ``as``."""
    source = LIBRARIES + snippets(TAGS)[example] + show
    return Template(source).render(Context(context)).strip()


class TestTemplateTagExamples:
    def test_every_example_has_a_marker_and_a_body(self):
        found = snippets(TAGS)

        assert len(found) == 28
        assert all(found.values())

    def test_is_active_marks_the_current_section(self):
        request = RequestFactory().get("/datasets/1/")

        out = render("is-active", request=request)

        assert '<li class="active">Datasets</li>' in out

    def test_unit_writes_powers_as_superscripts(self):
        assert render("unit") == "g/cm³"

    def test_display_url_drops_the_scheme_and_www(self):
        record = type("Record", (), {"url": "https://www.example.org/data"})()

        assert render("display-url", object=record) == "example.org/data"

    def test_notation_of_nothing_is_empty(self):
        class Described:
            type = None

        assert render("notation", description=Described()) == ""

    @pytest.mark.django_db
    def test_the_field_tags_read_a_sample(self):
        sample = SedimentSampleFactory(core_number="C-14")

        assert render("get-field", object=sample) == "core number"
        assert render("get-field-and-value", object=sample) == "core number: C-14"
        pairs = render("get-fields", object=sample, field_names=["core_number"])
        assert "core number: C-14" in pairs

    @pytest.mark.django_db
    def test_get_related_field_walks_the_path(self):
        sample = SedimentSampleFactory()

        out = render("get-related-field", "{{ found.1 }}", sample=sample)

        assert out == "name"

    @pytest.mark.django_db
    def test_registry_and_permalink_tags_render(self):
        sample = SedimentSampleFactory()
        request = RequestFactory().get("/")

        info = render(
            "get-registry-info", "{% if info %}registered{% endif %}", object=sample
        )
        link = render("permalink", "{{ link }}", sample=sample, request=request)

        assert info == "registered"
        assert link.startswith("http://testserver/")

    def test_safe_markdown_renders_html(self):
        project = type("P", (), {"description": "**bold**"})()

        assert "<strong>bold</strong>" in render("safe-markdown", project=project)

    def test_permission_tags(self):
        both = ["project.change_project"]

        assert render("has-perms", perms_list=both) == "Editor"
        held = ["dataset.change_dataset"]
        assert (
            render("has-permission", "{{ may_edit }}", user_permissions=held) == "True"
        )

    def test_avatar_falls_back_to_the_icon(self):
        assert "<svg" in render("avatar-url", person=None)

    @pytest.mark.django_db
    def test_profile_and_menu_tags(self):
        person = PersonFactory()
        request = RequestFactory().get("/")
        request.user = person
        request.resolver_match = None

        assert render("on-own-profile", "{{ on_profile }}", request=request) == "False"
        assert render("on-menu-page", "{{ on_menu }}", request=request) == "True"

    @pytest.mark.django_db
    def test_plugin_tags(self):
        sample = SedimentSampleFactory()
        request = RequestFactory().get("/")
        request.user = AnonymousUser()

        assert str(sample.uuid) in render("plugin-url", object=sample)
        assert str(sample.uuid) in render("plugin-url-deprecated", object=sample)
        held = render("holds-level", "{{ can_edit }}", object=sample, request=request)
        assert held == "False"

    @pytest.mark.django_db
    def test_contributor_tags(self):
        dataset = DatasetFactory()
        ada = PersonFactory(name="Ada Lovelace", first_name="Ada", last_name="Lovelace")
        credit = Crediting(dataset).add(ada)

        assert render("as-contributor", contribution=credit) == "Ada Lovelace"
        assert render("as-contributors", dataset=dataset) == "Ada Lovelace"
        assert render("contributor-name", person=ada) == "Lovelace, Ada"
        assert "Ada Lovelace" not in render("by-role", dataset=dataset)
        assert render("has-role", contribution=credit) == ""
        out = render("split-contributors", "{{ split.total }}", dataset=dataset)
        assert out == "1"


class TestRestApiExamples:
    def test_a_record_address_is_built_from_its_type_and_identifier(self):
        address = rest_api.record_address()

        assert address == ("/api/v1/samples/sediment-samples/smgvQVKcvohr7ManTzLJL8J/")
