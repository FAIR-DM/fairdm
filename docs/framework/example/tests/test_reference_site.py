"""The reference pages' claims hold: components, template tags, the dashboard, site search,
record fields, portal roles, record access and the REST API."""

import re
import textwrap
from pathlib import Path

import pytest
from django.conf import settings
from django.contrib.auth.models import AnonymousUser, Group
from django.core.exceptions import ValidationError
from django.db import transaction
from django.template import Context, Template
from django.template.loader_tags import BlockNode
from django.test import RequestFactory
from django.urls import NoReverseMatch, reverse
from sediments.factories import SedimentSampleFactory
from sediments.models import SedimentSample

from fairdm.contrib.contributors.choices import ContributionLevel
from fairdm.contrib.contributors.services.crediting import Crediting
from fairdm.factories import DatasetFactory, PersonFactory, ProjectFactory
from fairdm.utils.choices import Visibility

ROOT = Path(__file__).resolve().parents[4]
REFERENCE = ROOT / "docs" / "framework" / "reference"
FAIRDM = ROOT / "fairdm"


def run(code, name, namespace):
    """Run a code block of a page, so what it shows is what works."""
    exec(compile(code, name, "exec"), namespace)  # noqa: S102


def page(name):
    return (REFERENCE / name).read_text()


def blocks(text, language):
    """The fenced code blocks of one language in a page."""
    found = re.findall(rf"```{language}\n(.*?)```", text, re.S)
    return [textwrap.dedent(block) for block in found]


# Components -----------------------------------------------------------------


def component_tag(path, root):
    name = str(path.relative_to(root))[:-5]
    if name.endswith("/index"):
        name = name[:-6]
    return "c-" + name.replace("/", ".").replace("_", "-")


def component_templates():
    roots = [FAIRDM / "templates" / "cotton"]
    roots += sorted((FAIRDM / "core").glob("*/templates/cotton"))
    roots += sorted((FAIRDM / "contrib").glob("*/templates/cotton"))
    found = {}
    for root in roots:
        for path in sorted(root.rglob("*.html")):
            found[component_tag(path, root)] = path
    return found


def declared_attributes(path):
    """The attribute names a component's header comment declares, or its `c-vars`."""
    text = path.read_text()
    names = [match.group(1) for match in re.finditer(r"\{# @prop :?([\w-]+)[: ]", text)]
    if not names:
        vars_ = re.search(r"<c-vars(.*?)/>", text, re.S)
        if vars_:
            names = re.findall(r"(?:^|\s)([\w-]+)(?==|\s|$)", vars_.group(1))
    comment = re.search(r"Attributes:(.*?)(?:Slots:|\{% endcomment)", text, re.S)
    if not names and comment:
        names = re.findall(r"^\s{4}(\w+)\s+\u2013", comment.group(1), re.M)
    return set(names)


EXTRA = {"c-date": {"date"}}


def documented_components():
    text = page("components.md")
    entries = {}
    for part in re.split(r"\n### ", text)[1:]:
        heading, _, body = part.partition("\n")
        match = re.fullmatch(r"`(c-[^`]+)`", heading.strip())
        if not match:
            continue
        rows = re.search(r"\| Attribute \|.*?\n\|---.*?\n((?:\|.*\n)+)", body)
        names = set()
        if rows:
            names = {
                re.match(r"\| `([^`]+)`", row).group(1)
                for row in rows.group(1).splitlines()
            }
        entries[match.group(1)] = (names, body)
    return entries


def test_every_component_has_an_entry_and_every_entry_a_component():
    assert set(documented_components()) == set(component_templates())


def test_each_entry_lists_the_attributes_its_template_declares():
    templates = component_templates()
    for tag, entry in documented_components().items():
        names = entry[0]
        declared = declared_attributes(templates[tag]) | EXTRA.get(tag, set())
        assert names == declared, tag


def test_each_entry_lists_the_slots_its_template_declares():
    templates = component_templates()
    for tag, entry in documented_components().items():
        body = entry[1]
        text = templates[tag].read_text()
        declared_names = {
            a or b or "default"
            for a, b in re.findall(r"\{# @slot(?::(\w+)|\s+(\w+)\s*\|)?", text)
        }
        # a `Slot` table row shares its shape with the attribute table, so compare slot rows only
        slot_table = re.search(
            r"\| Slot \| Holds \|\n\|---\|---\|\n((?:\|.*\n)+)", body
        )
        rows = set()
        if slot_table:
            rows = {
                row.split("|")[1].strip().strip("`")
                for row in slot_table.group(1).splitlines()
            }
        assert rows == declared_names, (tag, rows, declared_names)


def test_every_example_uses_attributes_its_component_declares():
    templates = component_templates()
    allowed = {"class", "id", "only", "href", "tall"}
    templates = {**templates, "c-slot": None}
    for tag, entry in documented_components().items():
        body = entry[1]
        for example in re.findall(r"```django\n(.*?)```", body, re.S):
            for used, attrs in re.findall(
                r"<(c-[\w.-]+)((?:[^>{]|\{[{%].*?[}%]\})*)>", example
            ):
                attrs = re.sub(r"\{[{%].*?[}%]\}", "", attrs)
                attrs = re.sub(r'"[^"]*"', '""', attrs)
                assert used in templates, (tag, used)
                declared = (
                    (
                        declared_attributes(templates[used])
                        if templates[used]
                        else {"name"}
                    )
                    | EXTRA.get(used, set())
                    | allowed
                )
                for name in re.findall(r"(?:^|\s):?([\w-]+)(?==|\s|/|$)", attrs):
                    if name.startswith(("data-", "hx-", "aria-")):
                        continue
                    assert name in declared, (tag, used, name)


def test_the_component_names_follow_the_template_paths():
    templates = component_templates()
    assert templates["c-overview.sheet"].name == "sheet.html"
    assert (
        component_tag(
            FAIRDM / "templates/cotton/list/index.html", FAIRDM / "templates/cotton"
        )
        == "c-list"
    )
    assert "c-list.type-tabs" in templates
    assert "c-card.hierarchy.node" in templates


def test_the_overview_script_reads_the_data_attributes_the_page_lists():
    script = (FAIRDM / "static" / "js" / "overview.js").read_text()
    for name in ("data-filter-chips", "data-filter-more", "data-map"):
        assert name in script
    for key in ("dataset.lon", "dataset.lat", "dataset.pointsUrl", "dataset.bounds"):
        assert key in script


def test_the_dashboard_panels_carry_the_data_card_values_the_page_names():
    cards = set()
    for path in (FAIRDM / "templates" / "cotton" / "dashboard").glob("*.html"):
        cards |= set(re.findall(r'data-card="(\w+)', path.read_text()))
    assert {
        "setting_up",
        "start",
        "datasets",
        "projects",
        "organizations",
        "tools",
    } <= cards
    text = page("dashboard-page.md")
    for card in ("setting_up_narrow", "datasets", "projects", "organizations", "tools"):
        assert f"`{card}`" in text


# Template tags -----------------------------------------------------------------


def registered(library):
    return set(library.tags) | set(library.filters)


def test_every_tag_and_filter_of_the_three_libraries_has_an_entry():
    from fairdm.contrib.contributors.templatetags import contributor_tags
    from fairdm.contrib.plugins.templatetags import plugin_tags
    from fairdm.templatetags import fairdm as fairdm_tags

    text = page("template-tags.md")
    sections = re.split(r"\n## ", text)
    headings = {}
    for section in sections[1:]:
        title, _, body = section.partition("\n")
        found = re.findall(r"^### \{py:func\}`~?[\w.]*\.(\w+)`", body, re.M)
        headings[title] = {"notation" if n == "notation_filter" else n for n in found}
    for title, library in (
        ("The `fairdm` library", fairdm_tags),
        ("The `plugin_tags` library", plugin_tags),
        ("The `contributor_tags` library", contributor_tags),
    ):
        names = registered(library.register)
        assert headings[title] == names, title


def render(source, **context):
    return Template("{% load fairdm plugin_tags contributor_tags %}" + source).render(
        Context(context)
    )


def test_the_tag_examples_return_what_the_page_says():
    rf = RequestFactory()
    request = rf.get("/datasets/1/")
    assert render("{% is_active '/datasets/' %}", request=request) == "active"
    assert render("{% is_active '/samples/' %}", request=request) == ""
    with pytest.raises(KeyError):
        render("{% is_active '/datasets/' %}")
    assert render('{{ "g/cm**3"|unit }}') == "g/cm³"
    assert (
        render("{% display_url 'https://www.example.org/data' %}") == "example.org/data"
    )
    assert render("{{ value|notation }}", value=None) == ""
    with pytest.raises(
        Exception, match="not defined in the unit registry|UndefinedUnit"
    ):
        render('{{ "nonesuch"|unit }}')
    with pytest.raises(UnboundLocalError):
        render("{{ value|unit }}", value=3)
    assert (
        render("{% has_permission 'a.b' as x %}{{ x }}", user_permissions=["a.b"])
        == "True"
    )
    assert render("{{ perms|has_perms:'a.b,c.d' }}", perms=["c.d"]) == "True"
    assert render("{{ perms|has_perms:'a.b' }}", perms=["c.d"]) == "False"


@pytest.mark.django_db
def test_the_field_tags_on_a_sediment_sample():
    sample = SedimentSampleFactory(core_number="C-14")
    out = render(
        '{% get_field object "core_number" as field %}{{ field.name }}', object=sample
    )
    assert out == "core_number"
    assert (
        render('{% get_field object "nonesuch" as f %}{{ f }}', object=sample) == "None"
    )
    pair = render(
        '{% get_field_and_value object "core_number" as pair %}{{ pair.value }}',
        object=sample,
    )
    assert pair == "C-14"
    with pytest.raises(Exception, match="nonesuch"):
        render('{% get_field_and_value object "nonesuch" as p %}', object=sample)
    both = render(
        "{% get_fields object names as pairs %}{% for f, v in pairs %}{{ f.name }}={{ v }},{% endfor %}",
        object=sample,
        names=["core_number", "name"],
    )
    assert both.startswith("core_number=C-14,name=")
    found = render(
        '{% get_related_field object "dataset__name" as found %}{{ found.1 }}',
        object=sample,
    )
    assert found == "name"
    with pytest.raises(AttributeError):
        render('{% get_related_field object "nonesuch__name" as f %}', object=sample)
    from fairdm.templatetags.fairdm import get_registry_info

    assert get_registry_info(sample).model is SedimentSample
    assert get_registry_info(SedimentSample).model is SedimentSample
    assert get_registry_info(SedimentSample.objects.all()).model is SedimentSample
    assert (
        render(
            "{% get_registry_info object as info %}{{ info }}",
            object=PersonFactory.build(),
        )
        == "None"
    )
    with pytest.raises(NoReverseMatch):
        render("{% edit_url object %}", object=sample)


def test_the_avatar_tag_falls_back_to_the_default_icon_markup():
    assert "<svg" in render("{% avatar_url person %}", person=None)


@pytest.mark.django_db
def test_the_permalink_tag_builds_an_absolute_address():
    sample = SedimentSampleFactory()
    request = RequestFactory().get("/")
    link = render("{% permalink sample %}", sample=sample, request=request)
    assert link.startswith("http://testserver/")


@pytest.mark.django_db
def test_the_profile_tags():
    person = PersonFactory()
    other = PersonFactory()
    rf = RequestFactory()
    request = rf.get("/")
    request.user = person
    request.resolver_match = type(
        "Match", (), {"namespace": "contributor", "kwargs": {"uuid": str(person.uuid)}}
    )()
    assert render("{% on_own_profile %}", request=request) == "True"
    request.resolver_match = type(
        "Match", (), {"namespace": "contributor", "kwargs": {"uuid": str(other.uuid)}}
    )()
    assert render("{% on_own_profile %}", request=request) == "False"
    request.user = AnonymousUser()
    assert render("{% on_own_profile %}", request=request) == "False"


@pytest.mark.django_db
def test_the_plugin_tags():
    sample = SedimentSampleFactory()
    request = RequestFactory().get("/")
    request.user = PersonFactory()
    assert render("{% plugin_url 'loans' %}") == ""
    url = render("{% plugin_url 'loans' %}", object=sample)
    assert str(sample.uuid) in url
    with pytest.raises(Exception, match="Reverse|reverse"):
        render("{% plugin_url 'nonesuch' %}", object=sample)
    assert (
        render("{% holds_level 'edit' object %}", object=sample, request=request)
        == "False"
    )
    assert render("{% holds_level 'edit' object %}", object=sample) == "False"
    with pytest.raises(ValueError):
        render("{% holds_level 'own' object %}", object=sample, request=request)
    Crediting(sample).add(request.user)
    assert (
        render("{% holds_level 'view' object %}", object=sample, request=request)
        == "True"
    )


@pytest.mark.django_db
def test_the_contributor_tags():
    dataset = DatasetFactory()
    crediting = Crediting(dataset)
    ada = PersonFactory(name="Ada Lovelace")
    ben = PersonFactory(name="Ben Wu")
    credits = [crediting.add(ada), crediting.add(ben)]
    assert (
        render("{{ credit|as_contributor }}", credit=credits[0])
        == credits[0].contributor.name
    )
    assert render("{{ credit|as_contributor }}", credit=None) == "None"
    assert (
        render(
            "{% for c in credits|as_contributors %}{{ c.name }}|{% endfor %}",
            credits=[*credits, None],
        )
        == "Ada Lovelace|Ben Wu|"
    )
    assert render("{{ credits|as_contributors }}", credits=None) == "[]"
    assert render("{% contributor_name person %}", person=ada) == "Ada Lovelace"
    assert render("{% contributor_name person %}", person=None) == ""
    split = render(
        "{% split_contributors credits 1 as s %}{{ s.shown|length }}/{{ s.more }}/{{ s.total }}",
        credits=credits,
    )
    assert split == "2/0/2"
    split = render(
        "{% split_contributors credits 1 as s %}{{ s.shown|length }}/{{ s.more }}/{{ s.total }}",
        credits=credits + credits,
    )
    assert split == "1/3/4"
    assert render("{{ credit|has_role }}", credit="x") == "x"


# Dashboard -----------------------------------------------------------------


def block_names(template):
    from django.template.loader import get_template

    names = set()

    def walk(nodes):
        for node in nodes:
            if isinstance(node, BlockNode):
                names.add(node.name)
            walk(getattr(node, "nodelist", []) or [])

    walk(get_template(template).template.nodelist)
    return names


def test_the_dashboard_has_a_block_for_each_place_the_page_lists():
    text = page("dashboard-page.md")
    listed = set(re.findall(r"^\| `(dashboard\.\w+)` \|", text, re.M))
    assert listed == {
        name
        for name in block_names("fairdm/dashboard.html")
        if name.startswith("dashboard.")
    }
    assert {"page.heading", "page.actions"} <= block_names("fairdm/dashboard.html")


def test_the_home_view_attributes_are_the_ones_the_page_gives():
    from fairdm.views.generic import FairDMHomeView

    assert FairDMHomeView.dashboard_template_name == "fairdm/dashboard.html"
    assert FairDMHomeView.dashboard_work_limit == 5
    assert reverse("home") == "/"


@pytest.mark.django_db
def test_each_get_method_feeds_the_dash_key_the_page_names():
    from fairdm.views.generic import FairDMHomeView

    person = PersonFactory(first_name="Ana", name="Ana Silva")
    request = RequestFactory().get("/")
    request.user = person
    view = FairDMHomeView()
    view.request = request
    context = view.get_dashboard_context({})
    assert set(context["dash"]) == {
        "welcome",
        "start",
        "work",
        "organizations",
        "tools",
    }
    assert context["dash"]["welcome"]["title"] == "Welcome, Ana"
    assert set(context["dash"]["welcome"]) == {"title", "profile_url"}
    assert set(context["dash"]["work"]) == {
        "datasets",
        "dataset_count",
        "projects",
        "project_count",
    }
    assert set(context["dash"]["start"]) == {
        "create_project",
        "create_dataset",
        "importable",
    }
    assert set(context["dash"]["tools"]) == {
        "tokens_url",
        "docs_url",
        "account_url",
        "control_room_url",
    }
    assert context["dash"]["tools"]["control_room_url"] is None
    assert view.get_welcome(True)["title"] == "Welcome back, Ana"
    assert str(view.get_page_title()) == "Dashboard"
    assert view.get_page_lead() == ""


@pytest.mark.django_db
def test_work_records_carry_the_keys_the_page_lists():
    from fairdm.views.generic import FairDMHomeView

    person = PersonFactory()
    project = ProjectFactory(visibility=Visibility.PUBLIC)
    dataset = DatasetFactory(
        project=project, visibility=Visibility.PUBLIC, published=True
    )
    SedimentSampleFactory(dataset=dataset)
    contribution = Crediting(dataset).add(person)
    Crediting(project).add(person)
    request = RequestFactory().get("/")
    request.user = person
    view = FairDMHomeView()
    view.request = request
    work = view.get_work()
    record = work["datasets"][0]
    assert (record.access, record.state, record.n_samples, record.n_measurements) == (
        "view",
        "published",
        1,
        0,
    )
    assert (
        work["projects"][0].access,
        work["projects"][0].state,
        work["projects"][0].n_datasets,
    ) == (
        "view",
        "public",
        1,
    )
    entry = view.get_start()["importable"]
    assert entry == []
    Crediting(dataset).update(contribution, roles=[], level=ContributionLevel.EDIT)
    entry = view.get_start()["importable"][0]
    assert set(entry) == {"name", "project", "url", "search"}
    assert entry["search"] == f"{dataset.name} {project.name}".lower()


# Site search -----------------------------------------------------------------


def test_the_seven_kinds_are_registered_in_the_order_the_page_gives():
    from mvp.search.registry import default_registry

    from fairdm.search import register_kinds

    register_kinds()
    register_kinds()
    names = [kind.name for kind in default_registry.registered()]
    ours = [
        "projects",
        "datasets",
        "samples",
        "measurements",
        "people",
        "organizations",
        "literature",
    ]
    assert [name for name in names if name in ours] == ours
    text = page("site-search.md")
    for name in ours:
        assert f"| `{name}` |" in text


def test_each_kind_has_the_filter_set_and_ordering_the_table_gives():
    from fairdm import search

    expected = {
        "ProjectKind": ("ProjectFilter", ("name", "pk")),
        "DatasetKind": ("DatasetFilter", ("name", "pk")),
        "SampleKind": ("SampleFilter", ("name", "pk")),
        "MeasurementKind": ("MeasurementFilter", ("name", "pk")),
        "PeopleKind": ("PersonFilter", ("name", "pk")),
        "OrganizationKind": ("OrganizationFilter", ("name", "pk")),
        "LiteratureKind": ("ItemFilterSet", ("title", "pk")),
    }
    for name, (filterset, ordering) in expected.items():
        kind = getattr(search, name)
        assert kind.filterset_class.__name__ == filterset
        assert kind.ordering == ordering
    assert search.RecordKind.ordering == ("pk",)
    assert search.RecordKind.filterset_class is None
    with pytest.raises(NotImplementedError):
        search.RecordKind().records(None)
    with pytest.raises(NotImplementedError):
        search.RecordKind().describe(None)


def test_each_kind_matches_the_fields_the_table_gives():
    from fairdm import search

    def fields(kind):
        return set(kind.filterset_class.base_filters["q"].search_fields)

    assert fields(search.ProjectKind) == {"uuid", "name", "identifiers__value"}
    assert fields(search.DatasetKind) == {
        "name",
        "uuid",
        "identifiers__value",
        "descriptions__value",
        "keywords__search_text",
    }
    assert fields(search.SampleKind) == {"name", "local_id", "uuid"}
    assert fields(search.MeasurementKind) == {"name", "local_id", "uuid"}
    assert fields(search.PeopleKind) == {"name", "alternative_names"}
    assert fields(search.OrganizationKind) == {"name", "alternative_names"}


@pytest.mark.django_db
def test_a_visitor_finds_a_public_sample_and_the_line_under_it():
    from fairdm.search import MeasurementKind, SampleKind

    project = ProjectFactory(visibility=Visibility.PUBLIC)
    dataset = DatasetFactory(
        project=project, visibility=Visibility.PUBLIC, published=True
    )
    sample = SedimentSampleFactory(dataset=dataset, name="Core C-14", local_id="LC-14")
    request = RequestFactory().get("/")
    request.user = AnonymousUser()
    kind = SampleKind()
    found = kind.find("C-14", request)
    assert list(found) == [sample]
    result = kind.result(found[0])
    assert result.url == sample.get_absolute_url()
    assert result.where == "Sediment sample"
    assert result.passage == f"LC-14 · {dataset.name}"
    assert MeasurementKind().describe.__doc__


@pytest.mark.django_db
def test_a_doi_prefix_alone_finds_no_literature():
    from fairdm.search import LiteratureKind

    request = RequestFactory().get("/")
    request.user = AnonymousUser()
    assert not LiteratureKind().find("doi:", request).exists()


def test_the_example_kind_on_the_page_runs():
    code = blocks(page("site-search.md"), "python")[0]
    namespace = {}
    run(code, "site-search.md", namespace)
    kind = namespace["SedimentKind"]()
    assert kind.name == "sediments"
    assert kind.ordering == ("name", "pk")
    assert kind.describe(type("Item", (), {"local_id": "LC-14"})) == (
        "Sediment core",
        "LC-14",
    )


# Record fields -----------------------------------------------------------------


def test_the_field_table_matches_the_fields_the_module_defines():
    from fairdm.contrib.autocomplete import fields

    table = page("record-fields.md")
    expected = {
        "Project": (("public", "view", "edit"), "view"),
        "Dataset": (("public", "view", "edit"), "view"),
        "Sample": (("public", "view", "edit"), "view"),
        "Measurement": (("public", "view", "edit"), "view"),
        "Person": (("public",), "public"),
        "Organization": (("public",), "public"),
    }
    for kind, (scopes, default) in expected.items():
        single = getattr(fields, f"{kind}ChoiceField")
        multiple = getattr(fields, f"{kind}MultipleChoiceField")
        assert single.scopes == multiple.scopes == scopes
        assert single.default_scope == multiple.default_scope == default
        assert (single.multiple, multiple.multiple) == (False, True)
        assert f"`{kind}ChoiceField` | `{kind}MultipleChoiceField`" in table
        assert single.kind == kind.lower()


def test_the_class_attributes_have_the_defaults_the_page_gives():
    from fairdm.contrib.autocomplete.fields import RecordFieldMixin

    assert RecordFieldMixin.view_class is None
    assert RecordFieldMixin.kind == ""
    assert RecordFieldMixin.default_scope == "view"
    assert RecordFieldMixin.multiple is False
    assert RecordFieldMixin.label == ""
    assert RecordFieldMixin.placeholder == ""
    assert RecordFieldMixin.count_text == ""
    assert RecordFieldMixin.search_in_list is True
    assert RecordFieldMixin.given_request is None
    assert RecordFieldMixin.scopes == ("public", "view", "edit")


def test_a_field_refuses_what_the_page_says_it_refuses():
    from fairdm.contrib.autocomplete.fields import (
        DatasetChoiceField,
        PersonChoiceField,
        SampleChoiceField,
    )

    with pytest.raises(ValueError) as error:
        SampleChoiceField(scope="owner")
    assert str(error.value) == "scope must be one of public, view, edit, not 'owner'"
    with pytest.raises(ValueError):
        PersonChoiceField(scope="edit")
    with pytest.raises(ValueError):
        SampleChoiceField(scope="view", owner=1)
    with pytest.raises(ValueError):
        PersonChoiceField(owner=1)
    with pytest.raises(ValueError):
        SampleChoiceField(depends_on="project")
    with pytest.raises(ValueError):
        SampleChoiceField(prefer="project")
    with pytest.raises(ValueError):
        DatasetChoiceField(type=SedimentSample)
    with pytest.raises(ValueError):
        SampleChoiceField(type=PersonFactory._meta.model)
    SampleChoiceField(
        type=SedimentSample, depends_on="dataset", prefer="polymorphic_ctype"
    )


def test_the_two_example_forms_on_the_page_build():
    code = "\n".join(blocks(page("record-fields.md"), "python")[:1])
    namespace = {}
    run(code, "record-fields.md", namespace)
    form = namespace["CoreForm"]()
    assert set(form.fields) == {
        "dataset",
        "projects",
        "core",
        "person",
        "organizations",
    }
    assert form.fields["core"].depends_on == "dataset"
    assert form.fields["dataset"].scope == "edit"


def test_the_other_example_blocks_on_the_page_run():
    namespace = {}
    for code in blocks(page("record-fields.md"), "python"):
        if not any(
            name in code
            for name in ("CoreFilter", "CoreTagsForm", "LabForm", "CoreSourceForm")
        ):
            continue
        run(code, "record-fields.md", namespace)
    assert namespace["CoreFilter"].base_filters["dataset"].extra["scope"] == "public"
    assert namespace["CoreTagsForm"]().fields["tags"].allow_new is True
    assert namespace["LabForm"]().fields["ror"].label == "ROR ID"
    assert namespace["CoreSourceForm"]().fields["publication"].label == "Publication"


def test_tags_clean_to_stripped_unique_words_and_refuse_a_bad_scope():
    from fairdm.contrib.autocomplete.fields import TagsField

    field = TagsField(scope="public", allow_new=True)
    assert field.clean([" lake ", "lake", "", "core"]) == ["lake", "core"]
    assert field.label == "Tags"
    assert TagsField().scope == "view"
    assert TagsField().allow_new is False
    assert field.has_changed(["a", "b"], ["b", "a"]) is False
    with pytest.raises(ValueError):
        TagsField(scope="edit")


@pytest.mark.django_db
def test_a_tag_nobody_has_used_is_refused_unless_new_ones_are_allowed():
    from fairdm.contrib.autocomplete.fields import TagsField

    with pytest.raises(ValidationError) as error:
        TagsField(scope="public").clean(["nobody-uses-this"])
    assert error.value.code == "invalid_choice"


def test_the_ror_field_accepts_an_id_or_its_address_and_nothing_else():
    from fairdm.contrib.autocomplete.fields import RorChoiceField

    field = RorChoiceField(required=False)
    assert field.label == "ROR ID"
    assert field.clean("https://ror.org/04z8jg394") == "https://ror.org/04z8jg394"
    assert field.clean("") == ""
    with pytest.raises(ValidationError) as error:
        field.clean("not a ror id")
    assert error.value.code == "invalid_choice"
    assert error.value.messages == [
        "Enter a ROR ID, such as https://ror.org/04z8jg394."
    ]
    with pytest.raises(ValidationError) as required:
        RorChoiceField().clean("")
    assert required.value.code == "required"


def test_the_addresses_have_the_names_and_paths_the_page_gives():
    assert reverse("autocomplete:sample-edit") == "/autocomplete/records/sample/edit/"
    assert (
        reverse("autocomplete:project-profile")
        == "/autocomplete/records/project/profile/"
    )
    assert reverse("autocomplete:person-public") == "/autocomplete/records/person/"
    assert (
        reverse("autocomplete:organization-public")
        == "/autocomplete/records/organization/"
    )
    assert reverse("autocomplete:publication") == "/autocomplete/publication/"
    assert reverse("autocomplete:tag-public") == "/autocomplete/tags/public/"
    assert reverse("autocomplete:tag-view") == "/autocomplete/tags/view/"
    assert reverse("autocomplete:ror") == "/autocomplete/ror/"
    for kind in ("project", "dataset", "sample", "measurement"):
        for scope in ("public", "view", "edit", "profile"):
            assert (
                reverse(f"autocomplete:{kind}-{scope}")
                == f"/autocomplete/records/{kind}/{scope}/"
            )


def test_the_views_carry_the_limits_the_page_lists():
    from fairdm.contrib.autocomplete import views

    mixin = views.LimitedAutocompleteMixin
    assert (mixin.page_size, mixin.max_pages, mixin.max_query_length) == (20, 25, 100)
    assert mixin.allowed_filter_fields == []
    for view in (
        views.SampleAutocompleteView,
        views.MeasurementAutocompleteView,
    ):
        assert view.allowed_filter_fields == ["dataset", "polymorphic_ctype"]
    for view in (
        views.ProjectAutocompleteView,
        views.DatasetAutocompleteView,
        views.PersonAutocompleteView,
        views.OrganizationAutocompleteView,
        views.PublicationAutocompleteView,
        views.TagAutocompleteView,
        views.RorAutocompleteView,
    ):
        assert view.allowed_filter_fields == []
    assert views.SCOPES == ("public", "view", "edit")
    assert views.PROFILE == "profile"
    assert views.TAG_SCOPES == ("public", "view")
    scoped = views.scoped_view(views.SampleAutocompleteView, "edit")
    assert scoped.scope == "edit"
    assert views.RecordAutocompleteView.for_scope("edit")


def test_the_autocomplete_throttles_have_the_scopes_and_default_rates_the_page_lists():
    from fairdm.contrib.autocomplete import throttling

    expected = {
        "AutocompleteAnonBurstThrottle": ("autocomplete_anon_burst", "60/minute"),
        "AutocompleteAnonDailyThrottle": ("autocomplete_anon_day", "5000/day"),
        "AutocompleteUserBurstThrottle": ("autocomplete_user_burst", "240/minute"),
        "AutocompleteUserDailyThrottle": ("autocomplete_user_day", "50000/day"),
    }
    for name, (scope, rate) in expected.items():
        throttle = getattr(throttling, name)
        assert (throttle.scope, throttle.default_rate) == (scope, rate)


def test_the_filters_default_to_public_scope_and_the_api_gets_a_plain_filter():
    import django_filters

    from fairdm.contrib.autocomplete.fields import DatasetMultipleChoiceField
    from fairdm.contrib.autocomplete.filters import RecordMultipleFilter, TagFilter

    record_filter = RecordMultipleFilter(
        DatasetMultipleChoiceField, field_name="dataset"
    )
    assert record_filter.extra["scope"] == "public"
    assert isinstance(record_filter.for_api(), django_filters.ModelMultipleChoiceFilter)
    assert TagFilter(field_name="tags__name").extra["scope"] == "public"
    assert TagFilter.field_class.__name__ == "TagsField"


def test_the_contributor_filter_helpers_are_the_ones_the_page_names():
    from fairdm.contrib.contributors.filters import (
        OrganizationByUuidField,
        country_filter,
    )

    assert OrganizationByUuidField.search_in_list is False
    assert country_filter(field_name="country").label == "Country"


# Portal roles -----------------------------------------------------------------


def test_the_four_roles_are_declared_as_the_page_says():
    from fairdm.portal_roles import PortalRole, PortalRoles

    assert PortalRole._fields == (
        "name",
        "label",
        "permissions",
        "covers_registered_types",
    )
    assert PortalRole._field_defaults == {
        "permissions": (),
        "covers_registered_types": False,
    }
    assert PortalRoles.shipped_names() == [
        "Portal Administrator",
        "Data Curator",
        "Community Manager",
        "Developer",
    ]
    assert PortalRoles.rights_carrying() == [
        "Portal Administrator",
        "Data Curator",
        "Community Manager",
    ]
    assert PortalRoles.DEVELOPER.permissions == ()
    assert PortalRoles.DATA_CURATOR.covers_registered_types is True
    assert PortalRoles.ROLES == (
        PortalRoles.PORTAL_ADMINISTRATOR,
        PortalRoles.DATA_CURATOR,
        PortalRoles.COMMUNITY_MANAGER,
        PortalRoles.DEVELOPER,
    )
    assert PortalRoles.LEGACY_NAMES == {
        "Portal Administrators": "Portal Administrator",
        "Data Administrators": "Data Curator",
        "Developers": "Developer",
    }
    assert "project.view_project" in PortalRoles.DATA_CURATOR.permissions


@pytest.mark.django_db
def test_a_role_covers_the_registered_types_and_reconcile_installs_the_groups():
    from django.contrib.auth.models import Permission

    from fairdm.portal_roles import PortalRoles

    curator = PortalRoles.permissions_of(PortalRoles.DATA_CURATOR)
    assert "sediments.view_sedimentsample" in curator
    assert "sediments.change_grainsizemeasurement" in curator
    assert (
        PortalRoles.permissions_of(PortalRoles.COMMUNITY_MANAGER)
        == PortalRoles.COMMUNITY_MANAGER.permissions
    )

    PortalRoles.reconcile()
    assert set(PortalRoles.groups().values_list("name", flat=True)) == set(
        PortalRoles.shipped_names()
    )
    group = Group.objects.get(name="Community Manager")
    extra = Permission.objects.get(
        content_type__app_label="project", codename="view_project"
    )
    group.permissions.add(extra)
    PortalRoles.reconcile()
    assert not group.permissions.filter(pk=extra.pk).exists()
    assert group.permissions.filter(codename="change_person").exists()


@pytest.mark.django_db
def test_a_legacy_group_is_renamed_in_place_and_keeps_its_members():
    from fairdm.portal_roles import PortalRoles

    PortalRoles.reconcile()
    person = PersonFactory()
    group = Group.objects.get(name="Developer")
    group.user_set.add(person)
    Group.objects.filter(pk=group.pk).update(name="Developers")
    PortalRoles.reconcile()
    renamed = Group.objects.get(name="Developer")
    assert renamed.pk == group.pk
    assert renamed.user_set.filter(pk=person.pk).exists()
    assert not Group.objects.filter(name="Developers").exists()


@pytest.mark.django_db
def test_holding_a_role_is_read_from_the_group_and_the_backend_answers_objects_only():
    from fairdm.permissions import PortalRolePermissionBackend
    from fairdm.portal_roles import PortalRoles

    PortalRoles.reconcile()
    curator = PersonFactory()
    Group.objects.get(name="Data Curator").user_set.add(curator)
    superuser = PersonFactory(is_superuser=True, is_staff=True)
    sample = SedimentSampleFactory()
    assert PortalRoles.is_held_by(curator, PortalRoles.DATA_CURATOR) is True
    assert PortalRoles.is_held_by(curator, PortalRoles.COMMUNITY_MANAGER) is False
    assert PortalRoles.is_held_by(superuser, PortalRoles.DATA_CURATOR) is False
    assert PortalRoles.is_held_by(AnonymousUser(), PortalRoles.DATA_CURATOR) is False
    curator.is_active = False
    assert PortalRoles.is_held_by(curator, PortalRoles.DATA_CURATOR) is False
    curator.is_active = True

    assert PortalRoles.reaches_every_record(curator, "dataset.change_dataset") is True
    assert PortalRoles.reaches_every_record(superuser, "dataset.change_dataset") is True
    assert (
        PortalRoles.reaches_every_record(PersonFactory(), "dataset.change_dataset")
        is False
    )

    backend = PortalRolePermissionBackend()
    assert backend.has_perm(curator, "sample.change_sample", sample) is True
    assert backend.has_perm(curator, "sample.change_sample") is False
    assert (
        backend.has_perm(curator, "contributors.manage_organization", sample) is False
    )
    assert backend.has_perm(curator, "manage_organization", sample) is False
    assert backend.has_perm(PersonFactory(), "sample.change_sample", sample) is False
    assert (
        settings.AUTHENTICATION_BACKENDS[-1]
        == "fairdm.permissions.PortalRolePermissionBackend"
    )
    assert settings.AUTHENTICATION_BACKENDS == [
        "django.contrib.auth.backends.ModelBackend",
        "allauth.account.auth_backends.AuthenticationBackend",
        "fairdm.core.permissions.PolymorphicObjectPermissionBackend",
        "fairdm.contrib.contributors.permissions.OrganizationPermissionBackend",
        "fairdm.contrib.contributors.permissions.RecordLevelBackend",
        "fairdm.permissions.PortalRolePermissionBackend",
    ]


@pytest.mark.django_db
def test_a_shipped_role_cannot_be_deleted_or_renamed_but_other_groups_can():
    from fairdm.portal_roles import PortalRoles

    PortalRoles.reconcile()
    role = Group.objects.get(name="Developer")
    with pytest.raises(ValidationError) as deleted, transaction.atomic():
        role.delete()
    assert deleted.value.messages == [
        'FairDM requires the "Developer" role and refuses to delete it.'
    ]
    with pytest.raises(ValidationError), transaction.atomic():
        Group.objects.filter(name="Developer").delete()
    role.name = "Builders"
    with pytest.raises(ValidationError) as renamed, transaction.atomic():
        role.save()
    assert renamed.value.messages == [
        'FairDM requires the "Developer" role and refuses to rename it.'
    ]
    ours = Group.objects.create(name="Field team")
    ours.name = "Field crew"
    ours.save()
    ours.delete()


def test_the_receivers_are_connected_with_the_dispatch_uids_the_page_lists():
    from django.db.models.signals import post_migrate, pre_delete, pre_save

    uids = {lookup[0] for lookup in pre_delete.receivers} | {
        lookup[0] for lookup in pre_save.receivers
    }
    uids |= {lookup[0] for lookup in post_migrate.receivers}
    flat = {str(uid) for uid in uids}
    for uid in (
        "contributors.refuse_shipped_role_deletion",
        "contributors.refuse_shipped_role_rename",
        "fairdm.reconcile_portal_roles",
    ):
        assert any(uid in item for item in flat), uid


@pytest.mark.django_db
def test_the_admin_site_admits_a_rights_carrying_role_without_the_staff_flag():
    from fairdm.contrib.admin.sites import (
        CustomAdminSite,
        PortalAdminAuthenticationForm,
    )
    from fairdm.portal_roles import PortalRoles

    PortalRoles.reconcile()
    manager = PersonFactory(is_staff=False)
    Group.objects.get(name="Community Manager").user_set.add(manager)
    developer = PersonFactory(is_staff=False)
    Group.objects.get(name="Developer").user_set.add(developer)
    site = CustomAdminSite()
    request = RequestFactory().get("/admin/")
    request.user = manager
    assert site.has_permission(request) is True
    request.user = developer
    assert site.has_permission(request) is False
    assert site.login_form is PortalAdminAuthenticationForm
    PortalAdminAuthenticationForm(request).confirm_login_allowed(manager)
    with pytest.raises(ValidationError):
        PortalAdminAuthenticationForm(request).confirm_login_allowed(developer)


@pytest.mark.django_db
def test_the_team_page_lists_holders_by_role_in_a_fixed_number_of_queries(
    django_assert_num_queries, django_assert_max_num_queries
):
    from fairdm.contrib.contributors.views.team import TeamView
    from fairdm.portal_roles import PortalRoles

    PortalRoles.reconcile()
    ada = PersonFactory(name="Ada")
    ben = PersonFactory(name="Ben")
    Group.objects.get(name="Community Manager").user_set.add(ben, ada)
    assert reverse("team") == "/community/team/"
    assert TeamView.template_name == "contributors/team.html"
    assert TeamView.list_item_template == "contributors/contributor_card.html"
    assert TeamView.grid_config == {"cols": 1, "md": 2, "lg": 4, "gap": 4}
    assert str(TeamView.page_title) == "Portal Team"
    assert [str(a["text"]) for a in TeamView.page_info_actions] == [
        "About portal roles"
    ]
    view = TeamView()
    from django.db import connection
    from django.test.utils import CaptureQueriesContext

    with CaptureQueriesContext(connection) as few:
        roles = view.get_roles()
    for name in ("Cy", "Di", "Ed"):
        Group.objects.get(name="Developer").user_set.add(PersonFactory(name=name))
    with CaptureQueriesContext(connection) as many:
        TeamView().get_roles()
    assert len(many) == len(few)
    assert [entry["role"].name for entry in roles] == ["Community Manager"]
    assert [person.name for person in roles[0]["holders"]] == ["Ada", "Ben"]
    context = view.get_context_data()
    assert {"roles", "list_item_template", "grid_config"} <= set(context)


def test_the_example_team_view_subclass_builds():
    code = blocks(page("portal-roles.md"), "python")[-1]
    namespace = {}
    run(code, "portal-roles.md", namespace)
    assert namespace["PortalTeamView"].grid_config["md"] == 3


# Record access -----------------------------------------------------------------


def test_the_levels_have_the_values_and_labels_the_page_gives():
    assert [
        (level.name, level.value, str(level.label)) for level in ContributionLevel
    ] == [
        ("VIEW", 1, "Can view"),
        ("EDIT", 2, "Can edit"),
        ("MANAGE", 3, "Can manage"),
    ]


def test_each_codename_needs_the_level_the_table_gives():
    from fairdm.contrib.contributors.access import REQUIRED_LEVEL

    view = {f"view_{m}" for m in ("project", "dataset", "sample", "measurement")}
    edit = {
        f"{a}_{m}"
        for a in ("add", "change")
        for m in ("project", "dataset", "sample", "measurement")
    }
    edit |= {
        "import_data",
        "modify_metadata",
        "change_project_metadata",
        "change_dataset_metadata",
    }
    manage = {f"delete_{m}" for m in ("project", "dataset", "sample", "measurement")}
    manage |= {
        "add_contributor",
        "modify_contributor",
        "change_project_settings",
        "change_dataset_settings",
        "can_publish",
    }
    for level, names in (
        (ContributionLevel.VIEW, view),
        (ContributionLevel.EDIT, edit),
        (ContributionLevel.MANAGE, manage),
    ):
        assert {
            name for name, value in REQUIRED_LEVEL.items() if value == level
        } == names
    assert len(REQUIRED_LEVEL) == len(view | edit | manage)


@pytest.mark.django_db
def test_record_access_answers_as_the_page_says():
    from fairdm.contrib.contributors.access import RecordAccess

    project = ProjectFactory(visibility=Visibility.PUBLIC)
    dataset = DatasetFactory(
        project=project, visibility=Visibility.PUBLIC, published=True
    )
    sample = SedimentSampleFactory(dataset=dataset)
    person = PersonFactory()
    contribution = Crediting(dataset).add(person)
    Crediting(dataset).update(contribution, roles=[], level=ContributionLevel.EDIT)

    access = RecordAccess(sample)
    assert access.above == [dataset, project]
    assert access.kind == "sample"
    assert access.model.__name__ == "Sample"
    assert access.required_level("sample.change_sample") == ContributionLevel.EDIT
    assert access.required_level("change_sample") == ContributionLevel.EDIT
    assert (
        access.required_level("sediments.change_sedimentsample")
        == ContributionLevel.EDIT
    )
    assert access.required_level("sample.nonesuch") is None
    assert access.level_of(person) == ContributionLevel.EDIT
    assert access.level_of(AnonymousUser()) is None
    assert access.own_level(person) is None
    level, source = access.level_from_above(person)
    assert (level, source) == (ContributionLevel.EDIT, dataset)
    assert access.can_manage(person) is False
    assert [tuple(entry[:2]) for entry in access.people_above()] == [
        (person, ContributionLevel.EDIT)
    ]
    assert RecordAccess.is_core_model(SedimentSample) is False
    assert RecordAccess.is_core_record(sample) is True
    assert RecordAccess.is_core_record(None) is False
    assert RecordAccess.key(sample)[1] == str(sample.pk)
    assert person.has_perm("sample.change_sample", sample) is True
    assert person.has_perm("sample.delete_sample", sample) is False
    assert person.has_perm("sediments.change_sedimentsample", sample) is True


@pytest.mark.django_db
def test_a_move_that_leaves_nobody_to_manage_is_refused_with_no_manager():
    from fairdm.contrib.contributors.access import RecordAccess

    first = DatasetFactory()
    second = DatasetFactory()
    sample = SedimentSampleFactory(dataset=first)
    manager = PersonFactory(is_claimed=True)
    contribution = Crediting(first).add(manager)
    Crediting(first).update(contribution, roles=[], level=ContributionLevel.MANAGE)
    assert RecordAccess(sample).managers() == {manager.pk}
    sample.dataset = second
    with pytest.raises(ValidationError) as error:
        RecordAccess(sample).refuse_move_without_manager("dataset")
    assert error.value.error_dict["dataset"][0].code == "no_manager"


@pytest.mark.django_db
def test_the_queryset_methods_return_what_the_page_says():
    from fairdm.core.dataset.models import Dataset

    project = ProjectFactory(visibility=Visibility.PRIVATE)
    private = DatasetFactory(
        project=project, visibility=Visibility.PUBLIC, published=True
    )
    open_dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
    sample = SedimentSampleFactory(dataset=open_dataset)
    hidden = SedimentSampleFactory(dataset=private)
    person = PersonFactory()
    Crediting(private).add(person)

    assert list(Dataset.all_objects.get_visible()) == [open_dataset]
    assert set(Dataset.all_objects.outside_private_projects()) == {open_dataset}
    assert set(Dataset.all_objects.visible_to(None)) == {open_dataset}
    assert set(Dataset.all_objects.visible_to(person)) == {open_dataset, private}
    assert set(Dataset.all_objects.with_level(person, ContributionLevel.VIEW)) == {
        private
    }
    assert list(Dataset.all_objects.with_level(person, ContributionLevel.EDIT)) == []
    assert list(Dataset.all_objects.with_level(None, ContributionLevel.VIEW)) == []
    assert list(SedimentSample.objects.visible_to(None)) == [sample]
    assert set(SedimentSample.objects.visible_to(person)) == {sample, hidden}
    assert list(SedimentSample.objects.outside_private_projects()) == [sample]
    assert set(SedimentSample.objects.published()) == {sample, hidden}
    from fairdm.core.project.models import Project

    assert project not in Project.objects.get_visible()
    assert set(Dataset.all_objects.accessible_to(person, ContributionLevel.VIEW)) == {
        private
    }


@pytest.mark.django_db
def test_a_curator_is_offered_every_record_by_accessible_to():
    from fairdm.core.dataset.models import Dataset
    from fairdm.portal_roles import PortalRoles

    PortalRoles.reconcile()
    curator = PersonFactory()
    Group.objects.get(name="Data Curator").user_set.add(curator)
    DatasetFactory()
    assert (
        Dataset.all_objects.accessible_to(curator, ContributionLevel.EDIT).count()
        == Dataset.all_objects.count()
    )
    assert Dataset.all_objects.with_level(curator, ContributionLevel.EDIT).count() == 0


def test_the_visibility_conditions_are_q_objects_with_the_prefix_the_page_describes():
    from django.db.models import Q

    from fairdm.core.managers import no_private_project, released_to_everyone

    assert isinstance(released_to_everyone(), Q)
    assert "dataset__project__isnull" in str(no_private_project("dataset__"))
    assert "project__isnull" in str(no_private_project())


@pytest.mark.django_db
def test_the_manager_only_fields_are_withheld_from_anyone_who_cannot_manage():
    from fairdm.core.dataset.forms import DatasetForm
    from fairdm.core.forms import ManagerOnlyFieldsMixin
    from fairdm.core.project.forms import ProjectForm
    from fairdm.core.sample.forms import SampleFormMixin

    assert ManagerOnlyFieldsMixin.manager_only_fields == ()
    assert ProjectForm.manager_only_fields == ("visibility", "owner")
    assert DatasetForm.manager_only_fields == ("visibility", "project")
    assert SampleFormMixin.manager_only_fields == ("dataset",)
    code = blocks(page("contribution-levels-and-record-access.md"), "python")[-1]
    namespace = {}
    run(code, "levels.md", namespace)
    form_class = namespace["CoreForm"]
    sample = SedimentSampleFactory()
    stranger = RequestFactory().get("/")
    stranger.user = PersonFactory()
    assert "dataset" not in form_class(instance=sample, request=stranger).fields
    manager = PersonFactory()
    Crediting(sample.dataset).update(
        Crediting(sample.dataset).add(manager), roles=[], level=ContributionLevel.MANAGE
    )
    stranger.user = manager
    assert "dataset" in form_class(instance=sample, request=stranger).fields
    assert "dataset" in form_class(request=stranger).fields


# REST API -----------------------------------------------------------------

API = "/api/v1/"


def api_client(person=None):
    from rest_framework.test import APIClient

    client = APIClient()
    if person is not None:
        client.force_authenticate(person)
    return client


@pytest.fixture
def public_sample():
    from django.contrib.gis.geos import Point

    project = ProjectFactory(visibility=Visibility.PUBLIC)
    dataset = DatasetFactory(
        project=project, visibility=Visibility.PUBLIC, published=True
    )
    return SedimentSampleFactory(
        dataset=dataset,
        core_number="C-14",
        location=Point(9.17, 47.66, srid=4326),
        location_elevation=395.0,
    )


def test_every_address_in_the_table_has_the_route_name_the_page_gives():
    uuid = "abc"
    assert reverse("api:api-root") == "/api/v1/"
    for kind, plural in (
        ("project", "projects"),
        ("dataset", "datasets"),
        ("person", "people"),
        ("organization", "organizations"),
    ):
        assert reverse(f"api:{kind}-list") == f"/api/v1/{plural}/"
        assert (
            reverse(f"api:{kind}-detail", kwargs={"uuid": uuid})
            == f"/api/v1/{plural}/{uuid}/"
        )
    assert (
        reverse("api:samples-sediment-samples-list")
        == "/api/v1/samples/sediment-samples/"
    )
    assert (
        reverse("api:measurements-grain-size-measurements-list")
        == "/api/v1/measurements/grain-size-measurements/"
    )
    assert (
        reverse(
            "api:measurements-grain-size-measurements-detail", kwargs={"uuid": uuid}
        )
        == "/api/v1/measurements/grain-size-measurements/abc/"
    )
    assert reverse("api:api-schema") == "/api/v1/schema/"
    assert reverse("api:api-docs") == "/api/v1/docs/"
    from fairdm.api.endpoints import model_to_slug

    assert model_to_slug(SedimentSample) == "sediment-samples"


@pytest.mark.django_db
def test_the_methods_each_address_allows_are_the_ones_the_table_gives(public_sample):
    client = api_client(PersonFactory())
    assert client.options(f"{API}people/").status_code == 200
    for url, forbidden in (
        (f"{API}people/", "post"),
        (f"{API}organizations/", "post"),
    ):
        assert getattr(client, forbidden)(url, {}, format="json").status_code == 405
    detail = f"{API}samples/sediment-samples/{public_sample.uuid}/"
    allowed = client.options(detail)["Allow"]
    assert {"GET", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"} <= {
        m.strip() for m in allowed.split(",")
    }
    assert client.head(detail).status_code == 200


@pytest.mark.django_db
def test_a_sample_has_the_fields_the_page_lists_and_the_location_in_three_coordinates(
    public_sample,
):
    body = (
        api_client().get(f"{API}samples/sediment-samples/{public_sample.uuid}/").json()
    )
    assert list(body) == [
        "url",
        "html_url",
        "uuid",
        "name",
        "local_id",
        "status",
        "dataset",
        "location",
        "location_uncertainty",
        "added",
        "modified",
        "core_number",
        "depth",
        "collected_on",
        "texture",
        "descriptions",
        "dates",
        "identifiers",
        "keywords",
        "contributors",
    ]
    assert body["location"] == {"type": "Point", "coordinates": [9.17, 47.66, 395.0]}
    assert body["location_uncertainty"] is None
    assert set(body["dataset"]) == {"uuid", "url"}
    assert body["depth"]["unit"] == "meter"
    assert isinstance(body["depth"]["value"], float)
    assert "id" not in body and "pk" not in body


@pytest.mark.django_db
def test_a_project_and_a_dataset_have_the_fields_the_page_lists():
    project = ProjectFactory(visibility=Visibility.PUBLIC)
    dataset = DatasetFactory(
        project=project, visibility=Visibility.PUBLIC, published=True
    )
    client = api_client()
    body = client.get(f"{API}projects/{project.uuid}/").json()
    assert set(body) >= {
        "url",
        "html_url",
        "uuid",
        "name",
        "image",
        "status",
        "visibility",
        "funding",
        "owner",
        "added",
        "modified",
    }
    assert body["visibility"] == 1
    assert body["status"] in range(5)
    assert set(body["owner"]) == {"uuid", "url"}
    body = client.get(f"{API}datasets/{dataset.uuid}/").json()
    assert set(body) >= {
        "url",
        "html_url",
        "uuid",
        "name",
        "image",
        "project",
        "visibility",
        "published",
        "license",
        "added",
        "modified",
    }
    assert set(body["license"]) == {"name", "url"}
    assert {"descriptions", "dates", "identifiers", "keywords", "contributors"} <= set(
        body
    )


@pytest.mark.django_db
def test_a_measurement_has_a_sample_and_a_dataset_and_no_location_of_its_own(
    public_sample,
):
    from sediments.factories import GrainSizeMeasurementFactory

    measurement = GrainSizeMeasurementFactory(
        sample=public_sample, dataset=public_sample.dataset
    )
    body = (
        api_client()
        .get(f"{API}measurements/grain-size-measurements/{measurement.uuid}/")
        .json()
    )
    assert {"sample", "dataset", "location", "location_uncertainty"} <= set(body)
    assert body["location"] is None


@pytest.mark.django_db
def test_a_credit_has_the_fields_the_page_lists():
    dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
    person = PersonFactory(first_name="Ada", last_name="Lovelace")
    Crediting(dataset).add(person)
    body = api_client().get(f"{API}datasets/{dataset.uuid}/").json()
    credit = body["contributors"][0]
    assert set(credit) == {
        "uuid",
        "url",
        "name",
        "type",
        "given_name",
        "family_name",
        "name_identifiers",
        "affiliation",
        "roles",
    }
    assert credit["type"] == "Personal"
    assert credit["given_name"] == "Ada"
    assert credit["name_identifiers"] == []
    assert credit["affiliation"] is None
    assert credit["roles"] == []


@pytest.mark.django_db
def test_people_and_organizations_have_the_fields_the_page_lists():
    project = ProjectFactory(visibility=Visibility.PUBLIC)
    person = PersonFactory()
    client = api_client()
    listed = client.get(f"{API}people/").json()
    assert set(listed) == {"count", "next", "previous", "results"}
    assert set(listed["results"][0]) == {
        "url",
        "html_url",
        "uuid",
        "name",
        "given_name",
        "family_name",
        "identifiers",
        "primary_affiliation",
    }
    detail = client.get(f"{API}people/{person.uuid}/").json()
    assert set(detail) - set(listed["results"][0]) == {
        "alternative_names",
        "profile",
        "links",
        "languages",
        "image",
        "affiliations",
        "projects",
        "datasets",
    }
    assert detail["projects"].endswith(f"/api/v1/projects/?contributor={person.uuid}")
    orgs = client.get(f"{API}organizations/").json()["results"][0]
    assert set(orgs) == {
        "url",
        "html_url",
        "uuid",
        "name",
        "type",
        "country",
        "location",
        "identifiers",
    }
    org = client.get(f"{API}organizations/{project.owner.uuid}/").json()
    assert set(org) - set(orgs) == {
        "alternative_names",
        "profile",
        "city",
        "links",
        "image",
        "parent_organization",
        "sub_organizations",
        "members",
        "projects",
        "datasets",
    }


@pytest.mark.django_db
def test_a_superuser_is_not_listed_and_is_answered_as_unknown():
    root = PersonFactory(is_superuser=True, is_staff=True)
    assert api_client().get(f"{API}people/{root.uuid}/").status_code == 404
    assert root.name not in {
        p["name"] for p in api_client().get(f"{API}people/").json()["results"]
    }


@pytest.mark.django_db
def test_the_formats_answer_as_the_page_says():
    dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
    client = api_client()
    for key in ("json", "jsonld", "datacite", "dataset-summary", "datacite-xml"):
        assert (
            client.get(f"{API}datasets/{dataset.uuid}/?format={key}").status_code == 200
        ), key
    assert (
        client.get(f"{API}datasets/{dataset.uuid}/?format=nonesuch").status_code == 404
    )
    assert client.get(f"{API}datasets/?format=datacite").status_code == 404
    download = client.get(f"{API}datasets/{dataset.uuid}/?format=datacite&download=1")
    assert "attachment" in download["Content-Disposition"]
    page_response = client.get(f"/datasets/{dataset.uuid}/?format=datacite")
    assert page_response.status_code == 303
    assert page_response["Location"].endswith(
        f"/api/v1/datasets/{dataset.uuid}/?format=datacite"
    )
    assert "Accept" in page_response["Vary"]
    html = client.get(f"/datasets/{dataset.uuid}/", HTTP_ACCEPT="text/html")
    assert html.status_code == 200
    assert 'rel="cite-as"' in html["Link"]
    assert 'rel="describedby"' in html["Link"]
    assert "Accept" in html["Vary"]


@pytest.mark.django_db
def test_a_406_names_the_kind_and_the_format():
    person = PersonFactory()
    for key in ("datacite", "datacite-xml", "dataset-summary"):
        response = api_client().get(f"{API}people/{person.uuid}/?format={key}")
        if response.status_code == 406:
            assert response.json()["detail"] == f"A person has no {key} format."
            return
    pytest.fail("no format is missing for a person")


@pytest.mark.django_db
def test_the_paging_ordering_and_filters_work_as_the_page_says(public_sample, settings):
    dataset = public_sample.dataset
    other = SedimentSampleFactory(dataset=dataset, core_number="C-02")
    client = api_client()
    listed = client.get(f"{API}samples/sediment-samples/?ordering=-core_number").json()
    assert listed["count"] == 2
    assert [row["core_number"] for row in listed["results"]] == ["C-14", "C-02"]
    assert (
        client.get(f"{API}samples/sediment-samples/?ordering=core_number").json()[
            "results"
        ][0]["uuid"]
        == other.uuid
    )
    assert (
        client.get(f"{API}samples/sediment-samples/?core_number=C-02").json()["count"]
        == 1
    )
    assert (
        client.get(f"{API}samples/sediment-samples/?dataset={dataset.uuid}").json()[
            "count"
        ]
        == 2
    )
    assert (
        client.get(f"{API}samples/sediment-samples/?dataset={dataset.pk}").status_code
        == 400
    )
    assert (
        client.get(f"{API}samples/sediment-samples/?dataset=nonesuch").status_code
        == 400
    )
    page = client.get(f"{API}samples/sediment-samples/?page_size=1").json()
    assert len(page["results"]) == 1 and page["next"]
    settings.FAIRDM_API_MAX_PAGE_SIZE = 1
    assert (
        len(
            client.get(f"{API}samples/sediment-samples/?page_size=50").json()["results"]
        )
        == 1
    )
    assert (
        client.get(f"{API}samples/sediment-samples/?modified_after=2999-01-01").json()[
            "count"
        ]
        == 0
    )
    assert (
        client.get(f"{API}samples/sediment-samples/?modified_before=2999-01-01").json()[
            "count"
        ]
        == 2
    )
    assert (
        client.get(
            f"{API}samples/sediment-samples/?modified_after=notadate"
        ).status_code
        == 400
    )


def test_the_ordering_fields_are_the_ones_the_page_lists():
    from fairdm.api.viewsets import (
        DatasetViewSet,
        OrganizationViewSet,
        PersonViewSet,
        ProjectViewSet,
    )

    assert ProjectViewSet.ordering_fields == (
        "name",
        "added",
        "modified",
        "status",
        "uuid",
    )
    assert DatasetViewSet.ordering_fields == ("name", "added", "modified", "uuid")
    assert PersonViewSet.ordering_fields == (
        "name",
        "last_name",
        "added",
        "modified",
        "uuid",
    )
    assert OrganizationViewSet.ordering_fields == ("name", "added", "modified", "uuid")


@pytest.mark.django_db
def test_the_contributor_and_people_filters_answer_as_the_page_says():
    public = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
    private = DatasetFactory(visibility=Visibility.PRIVATE)
    person = PersonFactory()
    Crediting(public).add(person)
    Crediting(private).add(person)
    client = api_client()
    assert [
        row["uuid"]
        for row in client.get(f"{API}datasets/?contributor={person.uuid}").json()[
            "results"
        ]
    ] == [public.uuid]
    assert client.get(f"{API}datasets/?contributor=nonesuch").json()["count"] == 0
    assert client.get(f"{API}datasets/?contributor={person.pk}").json()["count"] == 0
    assert client.get(f"{API}people/?organization={person.pk}").status_code == 400
    assert (
        client.get(f"{API}people/?identifier=0000-0000-0000-0000").json()["count"] == 0
    )
    assert client.get(f"{API}organizations/?type=nonesuch").status_code == 400
    assert client.get(f"{API}organizations/?top_level=true").status_code == 200
    assert client.get(f"{API}organizations/?parent_organization=1").status_code == 400


@pytest.mark.django_db
def test_authentication_follows_the_page():
    from knox.models import AuthToken
    from rest_framework.test import APIClient

    person = PersonFactory()
    token = AuthToken.objects.create(person)[1]
    client = APIClient()
    assert (
        client.post(f"{API}projects/", {"name": "x"}, format="json").status_code == 401
    )
    client.credentials(HTTP_AUTHORIZATION=f"Token {token}")
    assert (
        client.post(f"{API}projects/", {"name": "x"}, format="json").status_code == 201
    )
    client.credentials(HTTP_AUTHORIZATION="Token nonesuch")
    assert client.get(f"{API}projects/").status_code == 401
    assert settings.REST_KNOX["TOKEN_LIMIT_PER_USER"] == 10
    assert settings.REST_KNOX["AUTO_REFRESH"] is False
    assert reverse("account_api_tokens") == "/account/tokens/"
    csrf = APIClient(enforce_csrf_checks=True)
    csrf.force_login(person)
    assert csrf.post(f"{API}projects/", {"name": "y"}, format="json").status_code == 403


@pytest.mark.django_db
def test_the_permission_table_answers_as_the_page_says():
    public = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
    private = DatasetFactory(visibility=Visibility.PRIVATE)
    stranger = PersonFactory()
    viewer = PersonFactory()
    editor = PersonFactory()
    manager = PersonFactory(is_claimed=True)
    Crediting(private).add(viewer)
    Crediting(private).update(
        Crediting(private).add(editor), roles=[], level=ContributionLevel.EDIT
    )
    Crediting(private).update(
        Crediting(private).add(manager), roles=[], level=ContributionLevel.MANAGE
    )
    anon = api_client()
    assert anon.get(f"{API}datasets/{public.uuid}/").status_code == 200
    assert anon.get(f"{API}datasets/{private.uuid}/").status_code == 404
    assert (
        anon.patch(
            f"{API}datasets/{public.uuid}/", {"name": "x"}, format="json"
        ).status_code
        == 401
    )
    assert api_client(stranger).get(f"{API}datasets/{private.uuid}/").status_code == 404
    assert (
        api_client(stranger)
        .patch(f"{API}datasets/{public.uuid}/", {"name": "x"}, format="json")
        .status_code
        == 403
    )
    assert (
        api_client(viewer)
        .patch(f"{API}datasets/{private.uuid}/", {"name": "x"}, format="json")
        .status_code
        == 403
    )
    assert (
        api_client(stranger)
        .patch(f"{API}datasets/{private.uuid}/", {"name": "x"}, format="json")
        .status_code
        == 404
    )
    assert (
        api_client(editor)
        .patch(f"{API}datasets/{private.uuid}/", {"name": "Edited"}, format="json")
        .status_code
        == 200
    )
    forbidden = api_client(editor).patch(
        f"{API}datasets/{private.uuid}/", {"visibility": 1}, format="json"
    )
    assert forbidden.status_code == 403
    same = api_client(editor).patch(
        f"{API}datasets/{private.uuid}/", {"visibility": 0}, format="json"
    )
    assert same.status_code == 200
    assert (
        api_client(manager)
        .patch(f"{API}datasets/{private.uuid}/", {"visibility": 1}, format="json")
        .status_code
        == 200
    )


@pytest.mark.django_db
def test_a_move_that_leaves_nobody_to_manage_is_answered_400_with_the_code():
    first = DatasetFactory()
    second = DatasetFactory()
    sample = SedimentSampleFactory(dataset=first)
    manager = PersonFactory(is_claimed=True)
    Crediting(first).update(
        Crediting(first).add(manager), roles=[], level=ContributionLevel.MANAGE
    )
    Crediting(second).update(
        Crediting(second).add(manager), roles=[], level=ContributionLevel.EDIT
    )
    response = api_client(manager).patch(
        f"{API}samples/sediment-samples/{sample.uuid}/",
        {"dataset": second.uuid},
        format="json",
    )
    assert response.status_code == 400
    assert response.json() == {
        "dataset": [
            "Nobody who can sign in would be able to manage this sample there. Choose another, "
            "or give someone the \u201cCan manage\u201d level on it first."
        ]
    }


@pytest.mark.django_db
def test_writing_a_record_follows_the_page():
    dataset = DatasetFactory(visibility=Visibility.PRIVATE)
    editor = PersonFactory()
    Crediting(dataset).update(
        Crediting(dataset).add(editor), roles=[], level=ContributionLevel.EDIT
    )
    client = api_client(editor)
    body = {
        "name": "Core C-1",
        "dataset": dataset.uuid,
        "core_number": "C-1",
        "depth": {"value": 1.5, "unit": "meter"},
    }
    created = client.post(f"{API}samples/sediment-samples/", body, format="json")
    assert created.status_code == 201
    assert created["Location"].endswith(
        f"/api/v1/samples/sediment-samples/{created.json()['uuid']}/"
    )
    assert created.json()["depth"] == {"value": 1.5, "unit": "meter"}
    address = f"{API}samples/sediment-samples/{created.json()['uuid']}/"
    ignored = client.patch(
        address,
        {"core_number": "C-15", "uuid": "other", "created_by": 1},
        format="json",
    )
    assert ignored.status_code == 200
    assert ignored.json()["core_number"] == "C-15"
    assert ignored.json()["uuid"] == created.json()["uuid"]
    bad = client.patch(address, {"depth": {"value": 1.5, "unit": "km"}}, format="json")
    assert bad.status_code == 400
    assert bad.json() == {"depth": ["The unit must be one of: meter."]}
    assert client.patch(address, {"depth": 3}, format="json").status_code == 400
    outside = client.post(
        f"{API}samples/sediment-samples/",
        {**body, "dataset": DatasetFactory().uuid},
        format="json",
    )
    assert outside.status_code == 400
    other = SedimentSampleFactory(dataset=dataset)
    other_address = f"{API}samples/sediment-samples/{other.uuid}/"
    assert client.delete(other_address).status_code == 403
    manager = PersonFactory()
    Crediting(dataset).update(
        Crediting(dataset).add(manager), roles=[], level=ContributionLevel.MANAGE
    )
    assert api_client(manager).delete(other_address).status_code == 204
    assert client.get(other_address).status_code == 404
    assert client.delete(address).status_code == 204


@pytest.mark.django_db
def test_a_project_with_a_public_dataset_and_a_sample_with_measurements_refuse_deletion():
    from sediments.factories import GrainSizeMeasurementFactory

    manager = PersonFactory(is_claimed=True)
    project = ProjectFactory(visibility=Visibility.PUBLIC)
    DatasetFactory(project=project, visibility=Visibility.PUBLIC, published=True)
    Crediting(project).update(
        Crediting(project).add(manager), roles=[], level=ContributionLevel.MANAGE
    )
    response = api_client(manager).delete(f"{API}projects/{project.uuid}/")
    assert response.status_code == 409
    assert (
        response.json()["detail"]
        == "This project has public datasets. Make them private or delete them first."
    )
    dataset = DatasetFactory(visibility=Visibility.PRIVATE)
    sample = SedimentSampleFactory(dataset=dataset)
    GrainSizeMeasurementFactory(sample=sample, dataset=dataset)
    Crediting(dataset).update(
        Crediting(dataset).add(manager), roles=[], level=ContributionLevel.MANAGE
    )
    response = api_client(manager).delete(
        f"{API}samples/sediment-samples/{sample.uuid}/"
    )
    assert response.status_code == 409
    assert (
        response.json()["detail"]
        == "Other records depend on this one. Delete or move them first."
    )


def test_the_api_settings_have_the_defaults_the_page_gives():
    from fairdm import throttling

    rest = settings.REST_FRAMEWORK
    assert rest["PAGE_SIZE"] == 100
    assert rest["DEFAULT_THROTTLE_RATES"]["anon_burst"] == "30/minute"
    assert rest["DEFAULT_THROTTLE_RATES"]["anon_day"] == "2000/day"
    assert rest["DEFAULT_THROTTLE_RATES"]["user_burst"] == "120/minute"
    assert rest["DEFAULT_THROTTLE_RATES"]["user_day"] == "20000/day"
    assert settings.FAIRDM_API_MAX_PAGE_SIZE == 1000
    assert settings.CORS_ALLOW_ALL_ORIGINS is True
    assert settings.CORS_URLS_REGEX == r"^/api/.*$"
    assert settings.CORS_ALLOWED_ORIGINS == []
    assert [
        throttle.scope
        for throttle in (
            throttling.AnonBurstThrottle,
            throttling.AnonDailyThrottle,
            throttling.UserBurstThrottle,
            throttling.UserDailyThrottle,
        )
    ] == [
        "anon_burst",
        "anon_day",
        "user_burst",
        "user_day",
    ]
    assert rest["DEFAULT_PERMISSION_CLASSES"] == [
        "fairdm.api.permissions.FairDMObjectPermissions"
    ]


def test_the_two_checks_the_page_lists_exist():
    import inspect

    from fairdm.api import checks as api_checks
    from fairdm.conf import checks as conf_checks

    assert 'id="fairdm.E600"' in inspect.getsource(api_checks)
    assert 'id="fairdm.E601"' in inspect.getsource(conf_checks)


@pytest.mark.django_db
def test_the_schema_has_the_two_schemes_and_the_six_headings():
    schema = api_client().get(f"{API}schema/?format=json").json()
    assert set(schema["components"]["securitySchemes"]) == {"tokenAuth", "cookieAuth"}
    tags = {
        tag
        for path in schema["paths"].values()
        for op in path.values()
        for tag in op.get("tags", [])
    }
    assert {
        "Projects",
        "Datasets",
        "People",
        "Organizations",
        "Samples",
        "Measurements",
    } <= tags
    assert not {tag for tag in tags if tag.startswith(("Sediment", "Grain"))}
    assert "SedimentSample" in schema["components"]["schemas"]
    assert "PatchedSedimentSample" in schema["components"]["schemas"]
    operations = {
        op["summary"]
        for path in schema["paths"].values()
        for op in path.values()
        if isinstance(op, dict) and "summary" in op
    }
    assert "sediment samples: list" in {summary.lower() for summary in operations}
    assert api_client().get(f"{API}schema/").status_code == 200
    assert api_client().get(f"{API}docs/").status_code == 200


@pytest.mark.django_db
def test_the_root_links_to_every_list():
    body = api_client().get(API).json()
    assert {
        "projects",
        "datasets",
        "people",
        "organizations",
        "samples/sediment-samples",
    } <= set(body)


def test_a_quantity_in_another_listed_unit_is_stored_in_the_base_unit():
    import copy

    from fairdm.api.serializers import QuantityValueField

    model_field = copy.copy(SedimentSample._meta.get_field("depth"))
    model_field.unit_choices = ["meter", "kilometer"]
    field = QuantityValueField(model_field=model_field)
    stored = field.to_internal_value({"value": 1.5, "unit": "kilometer"})
    assert field.to_representation(stored) == {"value": 1500.0, "unit": "meter"}
    with pytest.raises(Exception, match="The unit must be one of: meter, kilometer."):
        field.to_internal_value({"value": 1, "unit": "mile"})
