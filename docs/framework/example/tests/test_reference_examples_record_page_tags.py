"""The examples of the activity and import tags on the template tags page run."""

import re
from pathlib import Path

import pytest
from django.contrib.auth.models import AnonymousUser
from django.template import Context, Template
from django.test import RequestFactory

from fairdm.contributors.choices import ContributionLevel
from fairdm.factories import ContributionFactory, DatasetFactory, PersonFactory
from fairdm.utils.choices import Visibility

EXAMPLE = Path(__file__).resolve().parents[1]
TAGS = EXAMPLE / "reference" / "templates" / "reference" / "record_page_tags.html"

pytestmark = pytest.mark.django_db


def snippets():
    """The examples of the template file, by the name on their marker line."""
    parts = re.split(r"^\{# example: ([\w-]+) #\}\n", TAGS.read_text(), flags=re.M)
    return {
        name: body.strip() for name, body in zip(parts[1::2], parts[2::2], strict=True)
    }


def render(example, user, dataset):
    """Render an example for the dataset as the user."""
    request = RequestFactory().get("/")
    request.user = user
    context = Context({"request": request, "dataset": dataset})
    return Template(snippets()[example]).render(context).strip()


class TestRecordPageTagExamples:
    def test_a_dataset_created_published_shows_two_lines_and_no_link(self):
        dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=True)

        html = render("recent-activity", AnonymousUser(), dataset)

        assert html.endswith(": 2")
        assert "See all" not in html

    def test_the_chooser_is_offered_to_an_editor_and_not_to_a_visitor(self):
        dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
        editor = PersonFactory()
        ContributionFactory(
            content_object=dataset, contributor=editor, level=ContributionLevel.EDIT
        )

        assert render("import-chooser", editor, dataset) == "Import"
        assert render("import-chooser", AnonymousUser(), dataset) == ""
