"""The examples of the Sitemap reference page run, and say what the page says."""

from pathlib import Path

import pytest
from django.http import HttpResponse
from reference import sitemap as examples

from fairdm.factories import ProjectFactory
from fairdm.utils.choices import Visibility

PAGE = (Path(__file__).resolve().parents[2] / "reference" / "sitemap.md").read_text(
    encoding="utf-8"
)


@pytest.mark.django_db
class TestTheViews:
    def test_the_index_answers_and_is_kept_out_of_search_results(self, client):
        assert examples.read_the_index(client) == (200, "noindex, noodp, noarchive")

    def test_a_section_answers_and_a_missing_one_is_not_found(self, client):
        assert examples.read_a_section(client) == (200, 404)

    def test_the_index_refuses_a_post(self, client):
        assert client.post("/sitemap.xml").status_code == 405


class TestSitemaps:
    def test_the_sections_are_the_four_kinds_of_record(self):
        assert examples.sections() == [
            "projects",
            "datasets",
            "samples",
            "measurements",
        ]

    def test_the_page_lists_each_section(self):
        for key in examples.sections():
            assert f"| `{key}` |" in PAGE


@pytest.mark.django_db
class TestPublicRecords:
    def test_only_public_projects_are_listed_with_the_newest_change(self):
        public = ProjectFactory(visibility=Visibility.PUBLIC)
        ProjectFactory(visibility=Visibility.PRIVATE)

        items, latest = examples.public_projects()

        assert list(items) == [public]
        assert latest == public.modified


class TestIndexEntry:
    def test_last_mod_is_none_until_given(self):
        entry = examples.index_entry()

        assert entry.location.endswith("?p=2")
        assert entry.last_mod is None


class TestKeepOutOfSearchResults:
    def test_it_sets_the_header_and_returns_the_response(self):
        response = HttpResponse()

        assert examples.mark(response) is response
        assert response.headers["X-Robots-Tag"] == "noindex, noodp, noarchive"
