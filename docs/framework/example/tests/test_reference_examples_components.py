"""Every example on the components reference page compiles and renders."""

import re
from pathlib import Path

import pytest
from django import forms
from django.contrib.auth.models import AnonymousUser
from django.template import TemplateDoesNotExist, engines
from django.test import RequestFactory
from django.utils.html import escape
from django_cotton.compiler_regex import CottonCompiler
from sediments.factories import SedimentSampleFactory
from test_reference_site import (
    EXTRA,
    component_templates,
    declared_attributes,
    documented_components,
)

ROOT = Path(__file__).resolve().parents[4]
EXAMPLES = (
    ROOT
    / "docs"
    / "framework"
    / "example"
    / "reference"
    / "templates"
    / "reference"
    / "components.html"
)
MARKER = re.compile(r"\{# example: (.*?) #\}\n")


def examples():
    """The page's examples by the name of the entry they belong to."""
    parts = MARKER.split(EXAMPLES.read_text())
    return dict(zip(parts[1::2], parts[2::2], strict=True))


def render(source, **context):
    compiled = CottonCompiler().process(source)
    template = engines["django"].from_string(compiled)
    request = RequestFactory().get("/")
    request.user = AnonymousUser()
    return template.render(context, request)


class OrganizationForm(forms.Form):
    """What the onboarding step reads from the page: the new organization's form."""

    type = forms.CharField()
    city = forms.CharField()
    department = forms.CharField()
    start = forms.DateField()
    end = forms.DateField()


# What a page puts in the context for a component that reads it from there.
PAGE_CONTEXT = {"c-onboarding.affiliation-details": {"form": OrganizationForm()}}

# Entries whose own template names a component the package does not ship.
BROKEN = {"c-organization-card", "c-project.create-button"}

# Text an example gives a component as a plain value or as a slot.
SHOWN = re.compile(
    r'\b(?:title|label|text|value|unit|message|sub|badge)="([^"{}]+)"|>([^<>{}…]{4,})</c-'
)


def shown_text(source):
    return [escape(a or b) for a, b in SHOWN.findall(source)]


@pytest.fixture
def records(db):
    sample = SedimentSampleFactory(name="Core 3")
    return {
        "sample": sample,
        "object": sample,
        "dataset": sample.dataset,
        "project": sample.dataset.project,
        "edit": {"identifiers": "/samples/1/identifiers/"},
    }


class TestComponentExamples:
    def test_every_entry_has_an_example_and_every_example_an_entry(self):
        assert set(examples()) - {"end", "js/overview.js"} == set(
            documented_components()
        )

    def test_every_example_uses_only_attributes_its_component_declares(self):
        templates = component_templates()
        allowed = {"class", "id", "only", "href", "tall"}
        for name, source in examples().items():
            for used, attrs in re.findall(
                r"<(c-[\w.-]+)((?:[^>{]|\{[{%].*?[}%]\})*)>", source
            ):
                attrs = re.sub(r"\{[{%].*?[}%]\}", "", attrs)
                attrs = re.sub(r'"[^"]*"', '""', attrs)
                if used == "c-slot":
                    continue
                declared = (
                    declared_attributes(templates[used])
                    | EXTRA.get(used, set())
                    | allowed
                )
                for found in re.findall(r"(?:^|\s):?([\w-]+)(?==|\s|/|$)", attrs):
                    if found.startswith(("data-", "hx-", "aria-")):
                        continue
                    assert found in declared, (name, used, found)

    @pytest.mark.parametrize(
        "name", sorted(set(examples()) - {"end", "js/overview.js"} - BROKEN)
    )
    def test_each_example_renders_the_text_it_gives(self, name, records):
        html = render(examples()[name], **records, **PAGE_CONTEXT.get(name, {}))
        for text in shown_text(examples()[name]):
            assert text in html, (name, text)

    @pytest.mark.parametrize("name", sorted(BROKEN))
    def test_a_component_that_names_a_missing_component_cannot_render(
        self, name, records
    ):
        with pytest.raises(TemplateDoesNotExist, match="cotton/components/"):
            render(examples()[name], **records)

    def test_the_overview_script_example_is_plain_markup(self):
        source = examples()["js/overview.js"]
        assert 'data-lon="9.17"' in source
        assert 'data-lat="47.66"' in source
