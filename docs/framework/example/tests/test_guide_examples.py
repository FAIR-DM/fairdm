"""Every example the framework guides and the tutorial include runs as they say."""

import copy
import runpy
import subprocess
import sys
from pathlib import Path

import pytest
from django.conf import settings
from django.contrib.auth.models import AnonymousUser, Group
from django.contrib.gis.geos import Point
from django.template.loader import get_template, render_to_string
from django.test import RequestFactory, override_settings
from guide_examples import borrowing, claiming, places, records, uncrediting
from loans.forms import BorrowForm
from loans.models import Loan
from portal import guarded_permissions
from portal.field_project_create import FieldProjectCreateView
from portal.sample_edit import SampleEdit
from sediments.factories import GrainSizeMeasurementFactory, SedimentSampleFactory
from sediments.forms import SedimentSampleForm
from sediments.models import SedimentSample

from fairdm.contrib.onboarding.models import ProfileClaim
from fairdm.contributors.models import Affiliation, Organization, Person
from fairdm.contributors.services.crediting import Crediting
from fairdm.core.dataset.models import Dataset
from fairdm.core.sample.models import SampleRelation
from fairdm.core.vocabularies import DESCRIPTION_TYPES
from fairdm.factories import (
    DatasetDescriptionFactory,
    DatasetFactory,
    OrganizationFactory,
    PersonFactory,
    ProjectFactory,
)
from fairdm.portal_roles import PortalRoles
from fairdm.registry import registry
from fairdm.utils.choices import Visibility

EXAMPLE = Path(__file__).resolve().parents[1]
PORTAL_TEMPLATES = EXAMPLE / "portal" / "templates"
ROOT = EXAMPLE.parents[2]


def account(**given):
    """A person who can sign in."""
    return PersonFactory(is_claimed=True, password="x", **given)


@pytest.fixture
def dataset():
    project = ProjectFactory(visibility=Visibility.PUBLIC)
    return DatasetFactory(project=project, visibility=Visibility.PUBLIC, published=True)


@pytest.fixture
def portal_templates():
    """Put the portal's own templates ahead of every app's."""
    templates = copy.deepcopy(settings.TEMPLATES)
    templates[0]["DIRS"] = [PORTAL_TEMPLATES, *templates[0]["DIRS"]]
    with override_settings(TEMPLATES=templates):
        yield


@pytest.fixture
def cores(dataset):
    """Three cores: one at Karlsruhe, one at Zurich and one with no place."""
    return {
        "karlsruhe": SedimentSampleFactory(
            dataset=dataset,
            core_number="C-14",
            location=Point(8.4115, 49.0094, srid=4326),
            location_elevation=112.5,
            location_uncertainty=25,
        ),
        "zurich": SedimentSampleFactory(
            dataset=dataset,
            core_number="C-15",
            location=Point(8.5417, 47.3769, srid=4326),
        ),
        "nowhere": SedimentSampleFactory(dataset=dataset, core_number="C-16"),
    }


@pytest.mark.django_db
class TestClaimingExamples:
    def test_a_claimed_profile_refuses_the_join_with_a_readable_message(self):
        message = claiming.join(account(), account())

        assert message == "This profile has already been claimed."

    def test_a_manager_approves_the_one_waiting_claim(self):
        sample = SedimentSampleFactory(core_number="C-14")
        me = account(first_name="Ada", last_name="Byron", name="Ada Byron")
        ghost = Person.objects.create_unclaimed(first_name="Ada", last_name="Byron")
        Crediting(sample).add(ghost)
        claim = ProfileClaim.objects.create(
            claimant=me,
            profile=ghost,
            profile_name=ghost.name,
            evidence=ProfileClaim.Evidence.NAME,
        )
        manager = account()
        manager.groups.add(Group.objects.get(name=PortalRoles.COMMUNITY_MANAGER.name))

        message = claiming.approve_the_waiting_claim(manager)

        claim.refresh_from_db()
        assert message is None
        assert claim.status == ProfileClaim.Status.APPROVED

    def test_a_manager_who_made_the_claim_gets_the_refusal_message(self):
        manager = account()
        manager.groups.add(Group.objects.get(name=PortalRoles.COMMUNITY_MANAGER.name))
        ghost = Person.objects.create_unclaimed(first_name="Ada", last_name="Byron")
        ProfileClaim.objects.create(
            claimant=manager,
            profile=ghost,
            profile_name=ghost.name,
            evidence=ProfileClaim.Evidence.NAME,
        )

        message = claiming.approve_the_waiting_claim(manager)

        assert isinstance(message, str)
        assert message


class TestSettingsExamples:
    def test_the_profile_form_setting_names_the_portals_form(self):
        scope = runpy.run_path(str(EXAMPLE / "loans" / "profile_settings.py"))

        assert scope["FAIRDM_PROFILE_FORMS"] == {
            "person": "loans.profile.PersonProfileForm"
        }

    def test_the_exempt_addresses_extend_the_list_fairdm_sets(self):
        scope = runpy.run_path(
            str(EXAMPLE / "loans" / "exempt_urls.py"),
            init_globals={"MVP_COMPLIANCE_AGREEMENT_EXEMPT_URLS": ["/hijack/"]},
        )

        assert scope["MVP_COMPLIANCE_AGREEMENT_EXEMPT_URLS"] == [
            "/hijack/",
            "/loan-policy/",
        ]

    def test_the_project_setting_names_the_vocabulary_after_setup(self):
        program = (
            f"import sys; sys.path.insert(0, {str(EXAMPLE)!r});"
            "import cores.project_settings as s;"
            "print(s.FAIRDM_PROJECT['keywords']);"
            "print('INSTALLED_APPS' in vars(s))"
        )

        result = subprocess.run(  # noqa: S603 - runs this interpreter on fixed arguments
            [sys.executable, "-c", program],
            capture_output=True,
            text=True,
            check=False,
            cwd=ROOT,
        )

        assert result.returncode == 0, result.stderr[-2000:]
        assert result.stdout.splitlines() == [
            "['https://vocab.example.org/sediment-texture']",
            "True",
        ]


@pytest.mark.django_db
class TestCreditExamples:
    def test_the_last_manager_refusal_has_its_code(self, dataset):
        sample = SedimentSampleFactory(dataset=dataset, core_number="C-14")
        contribution = Crediting(sample).make_creator(account())

        codes = uncrediting.refusal_codes(sample, contribution)

        assert codes == ["last_manager"]

    def test_a_person_is_affiliated_as_pending_with_a_managed_organization(self):
        person, other = PersonFactory(), PersonFactory()
        managed = OrganizationFactory(name="Geological Survey")
        Affiliation.objects.create(
            person=other, organization=managed, type=Affiliation.MembershipType.OWNER
        )

        affiliation = uncrediting.affiliate(person, managed)

        assert affiliation.type == Affiliation.MembershipType.PENDING
        assert affiliation.is_primary is True


@pytest.mark.django_db
class TestPlaceExamples:
    def test_a_core_keeps_its_place_elevation_and_uncertainty(self, dataset):
        core = places.place_a_core(dataset)

        core = SedimentSample.all_objects.get(pk=core.pk)
        assert (core.location.x, core.location.y) == (8.4115, 49.0094)
        assert (core.location_elevation, core.location_uncertainty) == (112.5, 25)

    def test_the_lookups_find_cores_by_area_and_by_distance(self, cores):
        zurich, karlsruhe = places.cores_in_an_area_and_near_a_site()

        assert {core.core_number for core in zurich} == {"C-15"}
        assert {core.core_number for core in karlsruhe} == {"C-14"}

    def test_the_nearest_core_comes_first_with_its_distance(self, cores, capsys):
        places.cores_by_distance()

        lines = capsys.readouterr().out.splitlines()
        assert [line.split()[0] for line in lines] == ["C-14", "C-15", "C-16"]
        assert lines[2].endswith("None")

    def test_a_measurement_is_where_its_sample_is(self, cores, dataset):
        measurement = GrainSizeMeasurementFactory(
            sample=cores["karlsruhe"], dataset=dataset
        )

        _, place = places.where_a_measurement_is(None, measurement)

        assert place == ("sample", 49.0094)

    def test_a_dataset_has_the_box_around_its_places(self, cores, dataset):
        edges = places.the_box_around_a_dataset(dataset, None)

        assert edges == (8.4115, 47.3769, 8.5417, 49.0094)


@pytest.mark.django_db
class TestRecordExamples:
    def test_the_default_manager_leaves_out_private_datasets(self, dataset):
        private = DatasetFactory(visibility=Visibility.PRIVATE)

        public, every = records.public_and_every_dataset()

        assert set(public) == {dataset}
        assert set(every) == {dataset, private}
        assert Dataset.all_objects.count() == 2

    def test_the_default_manager_of_a_sample_follows_its_own_dataset(self):
        private = DatasetFactory(visibility=Visibility.PRIVATE)
        sample = SedimentSampleFactory(dataset=private)

        released, every = records.released_and_every_sample(private)

        assert list(released) == []
        assert [row.pk for row in every] == [sample.pk]

    def test_a_section_is_related_to_its_core(self, dataset):
        core = SedimentSampleFactory(dataset=dataset)
        section = SedimentSampleFactory(dataset=dataset)

        relation = records.relate(section, core)

        assert relation in SampleRelation.objects.all()
        assert list(core.get_children()) == [section]

    def test_a_valid_borrow_form_saves_the_loan_of_the_borrower(self, dataset):
        person = account()
        sample = SedimentSampleFactory(dataset=dataset)
        request = RequestFactory().post(
            "/",
            {"dataset": dataset.pk, "sample": sample.pk, "purpose": "Pollen"},
        )
        request.user = person

        loan = borrowing.borrow(request)

        assert loan == Loan.objects.get()
        assert loan.borrower == person
        assert loan.sample.pk == sample.pk

    def test_a_project_field_for_one_person_offers_their_projects(self):
        person = account()
        mine = ProjectFactory(name="My private project", visibility=Visibility.PRIVATE)
        ProjectFactory(name="Private project", visibility=Visibility.PRIVATE)
        Crediting(mine).add(person)

        def offered(viewer):
            field = borrowing.projects_of(person)
            request = RequestFactory().get("/")
            request.user = viewer
            form = BorrowForm(request=request)
            form.fields["dataset"] = field
            form["dataset"]
            return [project.name for project in field.offered()]

        assert offered(person) == ["My private project"]
        assert offered(PersonFactory()) == []


@pytest.mark.django_db
class TestPermissionExamples:
    def test_a_permission_is_granted_read_and_removed(self):
        archivist = account()
        repository = OrganizationFactory()

        allowed, held, reachable = guarded_permissions.grant_and_read(
            archivist, repository
        )

        assert allowed is True
        assert held == ["change_contributor"]
        assert list(reachable) == []
        assert Organization.objects.filter(pk=repository.pk).exists()


class TestViewExamples:
    def test_the_edit_view_hands_the_request_to_the_form(self):
        request = RequestFactory().get("/")
        view = SampleEdit()
        view.setup(request)
        view.object = None

        kwargs = view.get_form_kwargs()

        assert SampleEdit.form_class is SedimentSampleForm
        assert kwargs["request"] is request

    def test_the_create_view_keeps_the_mixin_that_credits_the_creator(self):
        names = [base.__name__ for base in FieldProjectCreateView.__mro__]

        assert names.index("LoginRequiredMixin") < names.index("CreatedByUserMixin")
        assert names.index("CreatedByUserMixin") < names.index("FairDMCreateView")


@pytest.mark.django_db
class TestTemplateExamples:
    def test_a_button_is_drawn_for_a_person_who_may_edit(self, portal_templates):
        sample = SedimentSampleFactory()
        editor = account()
        Crediting(sample).make_creator(editor)
        request = RequestFactory().get("/")
        request.user = editor

        html = render_to_string(
            "portal/decide_button.html", {"sample": sample}, request=request
        )
        visitor = RequestFactory().get("/")
        visitor.user = AnonymousUser()
        hidden = render_to_string(
            "portal/decide_button.html", {"sample": sample}, request=visitor
        )

        assert "Decide" in html
        assert "Decide" not in hidden

    def test_a_purpose_is_rendered_as_clean_markdown(self, portal_templates):
        loan = Loan(purpose="Pollen **counts** <script>alert(1)</script>")

        html = render_to_string("portal/loan_purpose.html", {"loan": loan})

        assert html.strip() == (
            '<div class="prose max-w-none"><p>Pollen <strong>counts</strong> </p></div>'
        )

    def test_a_summary_is_plain_text_and_absent_without_an_abstract(
        self, portal_templates
    ):
        dataset = DatasetFactory()
        assert (
            render_to_string(
                "portal/abstract_summary.html", {"dataset": dataset}
            ).strip()
            == ""
        )
        DatasetDescriptionFactory(
            related=dataset,
            type_id=f"{DESCRIPTION_TYPES}/abstract",
            value="## Background\n\nA core of **fine** silt.",
        )

        html = render_to_string("portal/abstract_summary.html", {"dataset": dataset})

        assert html.strip() == "<p>Background — A core of fine silt.</p>"

    def test_the_registry_names_a_type_and_nothing_for_a_stranger(
        self, portal_templates
    ):
        known = render_to_string(
            "portal/registry_name.html", {"object": SedimentSample}
        )
        stranger = render_to_string("portal/registry_name.html", {"object": Loan})

        expected = registry.get_for_model(SedimentSample).get_verbose_name_plural()
        assert known.strip() == str(expected)
        assert stranger.strip() == ""

    def test_the_request_control_is_absent_without_an_address(self):
        template = get_template("loans/request_control.html")

        shown = template.render(
            {"loan_pages": {"request": "/samples/x/loans/request/"}}
        )
        absent = template.render({"loan_pages": {}})

        assert "Request a loan" in shown
        assert "Request a loan" not in absent

    def test_the_portal_overview_extends_the_addons(self, portal_templates):
        template = get_template("sediments/sedimentsample_overview.html")

        parent = template.template.nodelist[0].parent_name.var

        assert parent == "loans/sample_overview.html"

    def test_a_component_states_how_to_use_it_in_its_first_lines(self):
        source = (ROOT / "fairdm/templates/cotton/overview/panel.html").read_text()
        lines = source.splitlines()

        assert lines[0].startswith("{# @description A section of an overview page")
        assert lines[1].startswith('{# @prop title:text | description:"The heading.')
        assert lines[2].startswith("{# @prop count:text")
        assert lines[13].startswith("{# @slot <p>Panel content</p>")


class TestTutorialExamples:
    def test_part_four_is_the_plugin_without_the_decision_page(self):
        final = (EXAMPLE / "loans" / "plugins.py").read_text()
        stage = (EXAMPLE / "loans" / "plugins_part_4.py").read_text()

        assert stage == final.replace(
            "LoanDecision, LoanRequest", "LoanRequest"
        ).replace("[LoanRequest, LoanDecision]", "[LoanRequest]")
        compile(stage, "plugins_part_4.py", "exec")
