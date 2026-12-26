"""The home page reference holds: `reference/home-page.md`.

Its sections, blocks and context entries, the view's attributes and methods, and every
file the page includes.
"""

import ast
import inspect
import re
import runpy
from pathlib import Path

import pytest
from django.template import engines
from django.test import RequestFactory
from reference.home_page import FundedHomeView
from sediments.factories import SedimentSampleFactory
from sediments.views import HomeView

from fairdm.factories import DatasetFactory, ProjectFactory
from fairdm.utils.choices import Visibility
from fairdm.views.generic import FairDMHomeView

EXAMPLE = Path(__file__).resolve().parents[1]
ROOT = EXAMPLE.parents[2]
REFERENCE = ROOT / "docs" / "portal-developers" / "reference"
PAGE = (REFERENCE / "home-page.md").read_text(encoding="utf-8")
LANDING = ROOT / "fairdm" / "templates" / "fairdm" / "landing.html"


def includes(text):
    """The files a page includes, with the options of each `literalinclude`."""
    found = re.findall(r"```\{literalinclude\} (\S+)\n((?::.*\n)*)", text)
    return [
        ((REFERENCE / path).resolve(), dict(re.findall(r":([\w-]+): ?(.*)", opts)))
        for path, opts in found
    ]


def table(text, header):
    """The rows of the table whose header starts with `header`, as lists of cells."""
    block = re.search(
        rf"^\| {re.escape(header)} \|.*\n\|[-| ]+\|\n((?:\|.*\n)+)", text, re.M
    )
    return [
        [cell.strip() for cell in row.strip().strip("|").split("|")]
        for row in block.group(1).splitlines()
    ]


def codes(cell):
    """The names written in code in a table cell."""
    return re.findall(r"`([^`]+)`", cell)


def landing_context(view_class=FairDMHomeView):
    view = view_class()
    view.request = RequestFactory().get("/")
    return view.get_landing_context({})


class TestTheIncludedFiles:
    """Every file the page includes loads, and its range markers are in it."""

    @pytest.mark.parametrize(
        "path, options", includes(PAGE), ids=lambda v: str(v)[-30:]
    )
    def test_the_file_loads_and_holds_its_markers(self, path, options):
        text = path.read_text(encoding="utf-8")
        for option in ("start-at", "end-before"):
            if option in options:
                assert options[option].strip('"') in text
        if path.suffix == ".html":
            engines["django"].from_string(text)
        elif path.name == "settings.py":
            ast.parse(text)
        elif path.name == "urls.py":
            assert runpy.run_path(str(path))["urlpatterns"]
        else:
            module = ".".join(path.relative_to(EXAMPLE).with_suffix("").parts)
            __import__(module)

    def test_the_page_includes_the_files_it_names(self):
        names = {path.relative_to(ROOT).as_posix() for path, _ in includes(PAGE)}

        assert names == {
            "docs/portal-developers/example/sediments/templates/fairdm/landing.html",
            "docs/portal-developers/example/config/settings.py",
            "docs/portal-developers/example/config/urls.py",
            "docs/portal-developers/example/sediments/views.py",
            "docs/portal-developers/example/reference/home_page.py",
        }

    def test_the_settings_range_sets_the_hero_and_the_description(self):
        text = (EXAMPLE / "config" / "settings.py").read_text(encoding="utf-8")
        start = text.index("PORTAL_DESCRIPTION")
        shown = text[start : text.index("MVP_CONFIG", start)]
        names = [node.targets[0].id for node in ast.parse(shown).body]

        assert names == ["PORTAL_DESCRIPTION", "HOME_PAGE_CONFIG"]

    def test_the_example_portal_routes_its_own_view_at_the_root(self):
        urls = runpy.run_path(str(EXAMPLE / "config" / "urls.py"))["urlpatterns"]

        assert str(urls[0].pattern) == ""
        assert urls[0].callback.view_class is HomeView
        assert issubclass(HomeView, FairDMHomeView)


class TestTheSectionsTable:
    """Each section's block, component and context entry exist in FairDM."""

    def test_each_block_is_a_block_of_the_landing_template(self):
        blocks = set(re.findall(r"{% block ([\w.]+)", LANDING.read_text()))
        named = {codes(row[1])[0] for row in table(PAGE, "Section")}
        named |= {codes(row[0])[0] for row in table(PAGE, "Block")}

        assert named <= blocks

    def test_each_component_has_a_template(self):
        cotton = ROOT / "fairdm" / "templates" / "cotton"
        for row in table(PAGE, "Section"):
            tag = re.search(r"`c-([\w.]+)`", row[2]).group(1)
            path = cotton / (tag.replace(".", "/") + ".html")
            index = cotton / tag.replace(".", "/") / "index.html"
            assert path.exists() or index.exists(), tag

    @pytest.mark.django_db
    def test_each_context_entry_is_one_the_view_adds(self):
        named = set()
        for row in table(PAGE, "Section"):
            named |= {name for name in codes(row[3]) if not name.startswith("c-")}

        assert named <= set(landing_context())

    @pytest.mark.django_db
    def test_the_view_adds_the_people_count_and_the_registration_switch(self, settings):
        settings.ACCOUNT_ALLOW_REGISTRATION = False
        context = landing_context()

        assert context["allow_registration"] is False
        assert isinstance(context["people_count"], int)

    @pytest.mark.django_db
    def test_the_hero_and_about_have_the_keys_the_page_names(self):
        context = landing_context()
        hero = re.search(r"`hero` has the keys (.*?)\.", PAGE).group(1)
        about = re.search(r"`about` has (.*?)\.", PAGE).group(1)

        assert set(codes(hero)) == set(context["hero"])
        assert set(codes(about)) == set(context["about"])


class TestTheAttributes:
    """The attributes table quotes the view's defaults."""

    def test_each_default_is_the_views(self):
        for row in table(PAGE, "Attribute"):
            name = codes(row[0])[0]
            value = getattr(FairDMHomeView, name)
            if name == "hero_defaults":
                continue
            assert codes(row[1])[0] == str(value), name

    def test_the_hero_defaults_hold_the_keys_the_page_names(self):
        row = next(r for r in table(PAGE, "Attribute") if "hero_defaults" in r[0])
        defaults = FairDMHomeView.hero_defaults

        assert set(codes(row[2])) - {"HOME_PAGE_CONFIG", "True", "None"} == set(
            defaults
        )
        assert defaults["logo"] is True
        assert defaults["image"] is None

    def test_the_example_view_raises_two_limits(self):
        assert (HomeView.latest_limit, HomeView.people_limit) == (6, 12)


class TestTheMethods:
    """Each method entry names a method of the view, with its signature."""

    def entries(self):
        found = re.findall(
            r"^#### \{py:meth\}`~fairdm\.views\.generic\.FairDMHomeView\.(\w+)`\n\n"
            r"- \*\*Signature\*\*: `(.*?)`",
            PAGE,
            re.M,
        )
        assert len(found) == 10
        return found

    def test_each_signature_is_the_methods(self):
        for name, signature in self.entries():
            method = getattr(FairDMHomeView, name)
            parameters = list(inspect.signature(method).parameters)[1:]
            assert signature == f"{name}({', '.join(parameters)})"

    @pytest.mark.django_db
    def test_the_counts_leave_out_what_the_portal_has_none_of(self):
        project = ProjectFactory(visibility=Visibility.PUBLIC)
        DatasetFactory(project=project, visibility=Visibility.PUBLIC, published=True)
        counts = FairDMHomeView().get_counts()

        assert all(figure["value"] for figure in counts)
        assert {"title", "icon", "value"} == set(counts[0])
        assert "dataset" in [figure["icon"] for figure in counts]

    @pytest.mark.django_db
    def test_the_record_types_name_the_example_types(self):
        context = landing_context()

        assert set(context["sample_types"]) == {"shown", "more"}
        shown = context["sample_types"]["shown"]
        assert {"name", "description", "count", "url"} == set(shown[0])
        assert len(shown) <= FairDMHomeView.record_type_limit

    @pytest.mark.django_db
    def test_the_example_view_lists_only_published_datasets(self):
        project = ProjectFactory(visibility=Visibility.PUBLIC)
        published = DatasetFactory(
            project=project, visibility=Visibility.PUBLIC, published=True
        )
        DatasetFactory(project=project, visibility=Visibility.PUBLIC, published=False)
        SedimentSampleFactory(dataset=published)

        assert list(HomeView().get_latest_datasets()) == [published]

    @pytest.mark.django_db
    def test_the_example_hero_names_the_funder(self):
        hero = landing_context(FundedHomeView)["hero"]

        assert hero["eyebrow"] == "Funded by the German Research Foundation"
        assert hero["title"]
