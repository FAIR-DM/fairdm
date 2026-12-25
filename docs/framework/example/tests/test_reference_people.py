"""The people reference pages say what the code does."""

from pathlib import Path

import pytest
from django.contrib.auth.models import AnonymousUser
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import override_settings
from django.urls import NoReverseMatch, reverse
from loans.models import Loan
from sediments.factories import SedimentSampleFactory

from fairdm.contrib.contributors.choices import (
    AccountState,
    ContributionLevel,
    OrganizationType,
    SyncStatus,
)
from fairdm.contrib.contributors.forms.profile import (
    MAX_LINKS,
    LinesField,
    OrganizationProfileForm,
    PersonProfileForm,
    ProfileForm,
    language_choices,
    link_validator,
)
from fairdm.contrib.contributors.models import (
    Affiliation,
    Contribution,
    Contributor,
    ContributorIdentifier,
    Organization,
    OrganizationRequest,
    Person,
    WithheldProfile,
)
from fairdm.contrib.contributors.profiles import (
    active_then_recent,
    checklist,
    fill_slots,
    language_names,
    link_host,
    ranked_shares,
)
from fairdm.contrib.contributors.services.crediting import Crediting
from fairdm.contrib.contributors.services.withholding import (
    WITHHELD_NAME,
    Withholding,
    WithholdingRefused,
)
from fairdm.core.vocabularies import (
    CONTRIBUTOR_ROLES,
    IDENTIFIER_TYPES,
    ORCID,
    ROR,
)
from fairdm.factories import (
    DatasetFactory,
    OrganizationFactory,
    PersonFactory,
    ProjectFactory,
)
from fairdm.utils.choices import Visibility

COLLECTION = f"{CONTRIBUTOR_ROLES}/collection"
PREPARATION = f"{CONTRIBUTOR_ROLES}/preparation"


@pytest.fixture
def core():
    project = ProjectFactory(visibility=Visibility.PUBLIC)
    dataset = DatasetFactory(
        project=project, visibility=Visibility.PUBLIC, published=True
    )
    return SedimentSampleFactory(dataset=dataset, core_number="C-14")


def field(model, name):
    return model._meta.get_field(name)


# ---------------------------------------------------------------- Contributor


def test_contributor_fields_declare_the_quoted_defaults():
    assert field(Contributor, "uuid").editable is False
    assert field(Contributor, "uuid").unique is True
    assert field(Contributor, "name").max_length == 512
    assert field(Contributor, "alternative_names").default is list
    assert field(Contributor, "links").default is list
    assert field(Contributor, "lang").default is list
    assert field(Contributor, "synced_data").default is dict
    assert field(Contributor, "config").default is dict
    assert field(Contributor, "sync_status").default == ""
    assert field(Contributor, "sync_error").default == ""
    assert field(Contributor, "last_synced").default is None
    assert field(Contributor, "sync_status").max_length == 16
    for name in ("last_synced", "synced_data", "sync_status", "sync_error"):
        assert field(Contributor, name).editable is False
    assert Contributor._meta.ordering == ["name"]
    assert Contributor._meta.default_related_name == "contributors"
    assert field(Contributor, "image").resize_source == {
        "size": (1200, 1200),
        "format": "WEBP",
    }
    assert field(Contributor, "modified").db_index is True
    assert [c[0] for c in SyncStatus.choices] == ["succeeded", "failed"]


@pytest.mark.django_db
def test_a_query_on_contributor_returns_the_concrete_class(core):
    person = PersonFactory()
    org = OrganizationFactory()

    assert type(Contributor.objects.get(pk=person.pk)) is Person
    assert type(Contributor.objects.get(pk=org.pk)) is Organization
    assert person.type() == "person"
    assert Contributor.objects.get(pk=org.pk).polymorphic_ctype.model == "organization"
    assert (Person.is_organization, Organization.is_organization) == (False, True)
    assert Person.DEFAULT_IDENTIFIER == ORCID
    assert Organization.DEFAULT_IDENTIFIER == ROR
    assert Contributor.type_of is Contributor  # classproperty


@pytest.mark.django_db
def test_the_uuid_starts_with_c():
    person = PersonFactory()
    assert person.uuid[0] == "c"
    assert len(person.uuid) == 23
    assert person.get_absolute_url() == reverse(
        "contributor:overview", kwargs={"uuid": person.uuid}
    )
    assert person.get_update_url() == reverse(
        "contributor:overview-update", kwargs={"uuid": person.uuid}
    )
    assert person.get_api_url() == reverse(
        "api:person-detail", kwargs={"uuid": person.uuid}
    )


@pytest.mark.django_db
def test_initials():
    assert Contributor(name="Ada Lovelace").get_initials() == "AL"
    assert Contributor(name="Plato").get_initials() == "P"
    assert Contributor(name="").get_initials() == ""
    assert Organization(name="GFZ Helmholtz Centre").get_initials() == "GFZ"
    assert Organization(name="University of Potsdam").get_initials() == "UP"
    assert (
        Person(name="Ada Lovelace", first_name="Anna", last_name="Berg").get_initials()
        == "AB"
    )
    assert Person(name="Ada Lovelace").get_initials() == "AL"


@pytest.mark.django_db
def test_profile_image_falls_back_to_the_brand_icon():
    person = PersonFactory()
    assert person.profile_image().endswith("brand/icon.svg")


@pytest.mark.django_db
def test_links_and_languages_are_shaped_for_display():
    person = PersonFactory(
        links=["https://www.github.com/ada", "javascript:alert(1)"], lang=["en", "xx"]
    )
    assert person.get_links_display() == [
        {"url": "https://www.github.com/ada", "host": "github.com"}
    ]
    assert person.get_language_names() == ["English", "xx"]


@pytest.mark.django_db
def test_record_fetch_and_failed_fetch():
    person = PersonFactory()
    person.record_fetch({"name": "Ada"})
    assert person.synced_data == {"name": "Ada"}
    assert person.sync_status == "succeeded"
    assert person.sync_error == ""
    assert person.last_synced is not None
    person.record_failed_fetch("ORCID did not answer.")
    person.refresh_from_db()
    assert (person.sync_status, person.sync_error) == (
        "failed",
        "ORCID did not answer.",
    )
    assert person.synced_data == {}


@pytest.mark.django_db
def test_default_identifier_reads_the_identifier_of_the_default_type():
    person = PersonFactory()
    assert person.get_default_identifier() is None
    ident = ContributorIdentifier.objects.create(
        related=person, type_id=ORCID, value="0000-0002-1825-0097"
    )
    assert person.get_default_identifier() == ident
    assert person.default_identifier == ident
    assert person.orcid() == ident
    assert person.primary_organization is None


@pytest.mark.django_db
def test_credited_records_reach_the_contributor(core):
    person = PersonFactory()
    other = PersonFactory()
    contribution = person.add_to(core, roles=[COLLECTION])
    other.add_to(core)

    assert person.has_contribution_to(core) is True
    assert list(person.samples) == [core.sample_ptr] or list(person.samples) == [core]
    assert list(person.projects) == []
    assert list(person.datasets) == []
    assert list(person.credited_object_ids(type(core).__mro__[1])) == [core.pk]
    assert person.get_credit_totals() == [
        {"singular": "sample", "plural": "samples", "count": 1}
    ]
    assert person.get_credit_counts() == {"samples": 1}
    assert person.get_role_counts() == {"Collector": 1}
    assert list(person.get_recent_contributions()) == [contribution]
    assert list(person.get_collaborators()) == [other]
    assert person.get_collaborators()[0].collaboration_count == 1
    assert [c.kind for c in person.get_visible_contributions(AnonymousUser())] == [
        "sample"
    ]


@pytest.mark.django_db
def test_get_contributions_by_type(core):
    person = PersonFactory()
    person.add_to(core)
    project = core.dataset.project
    person.add_to(project)

    assert person.get_contributions_by_type("project").count() == 1
    assert person.get_contributions_by_type("sediments.SedimentSample").count() == 1
    assert person.get_contributions_by_type("sample").count() == 0


@pytest.mark.django_db
def test_the_public_lists_leave_out_private_records():
    person = PersonFactory()
    public = ProjectFactory(visibility=Visibility.PUBLIC)
    private = ProjectFactory(visibility=Visibility.PRIVATE)
    person.add_to(public)
    person.add_to(private)

    assert list(person.get_public_projects()) == [public]
    assert person.get_public_datasets().count() == 0


# --------------------------------------------------------------------- Person


def test_person_declares_its_fields_and_constraint():
    email = field(Person, "email")
    assert (email.null, email.blank, email.unique) == (True, True, True)
    claimed = field(Person, "is_claimed")
    assert (claimed.default, claimed.db_index) == (False, True)
    assert Person.USERNAME_FIELD == "email"
    assert Person.REQUIRED_FIELDS == []
    assert Person.username is None
    assert [c.name for c in Person._meta.constraints] == ["unique_person_email_ci"]
    assert field(Person, "preferences") is not None


@pytest.mark.django_db
def test_the_four_account_states():
    ghost = Person.objects.create_unclaimed("Ada", "Lovelace")
    invited = PersonFactory(email="ada@example.org")
    claimed = PersonFactory(is_claimed=True)
    inactive = PersonFactory(is_claimed=True, is_active=False)

    assert [p.account_state for p in (ghost, invited, claimed, inactive)] == [
        AccountState.GHOST,
        AccountState.INVITED,
        AccountState.CLAIMED,
        AccountState.INACTIVE,
    ]
    assert [c[0] for c in AccountState.choices] == [
        "ghost",
        "invited",
        "claimed",
        "inactive",
    ]
    assert ghost.name == "Ada Lovelace"
    assert ghost.email is None
    assert ghost.has_usable_password() is False
    assert Person.objects.ghost().get() == ghost
    assert Person.objects.invited().filter(pk=invited.pk).exists()
    assert not Person.objects.invited().filter(pk=ghost.pk).exists()
    assert Person.objects.claimed().get() == claimed
    assert Person.objects.inactive().get() == inactive
    assert set(Person.objects.real().unclaimed()) == {ghost, invited}
    assert set(Person.objects.real().active()) == {ghost, invited, claimed}


@pytest.mark.django_db
def test_can_sign_in_holds_an_account_and_can_reset_password():
    ghost = Person.objects.create_unclaimed("Ada", "Lovelace")
    claimed = PersonFactory(is_claimed=True)
    superuser = Person.objects.create_superuser("root@example.org", "pw")
    deactivated = PersonFactory(is_claimed=True, is_active=False)

    assert [p.can_sign_in() for p in (ghost, claimed, superuser, deactivated)] == [
        False,
        True,
        False,
        False,
    ]
    assert [p.holds_an_account() for p in (ghost, claimed, superuser, deactivated)] == [
        False,
        True,
        True,
        True,
    ]
    assert [p.can_reset_password() for p in (ghost, claimed, superuser)] == [
        False,
        True,
        True,
    ]


@pytest.mark.django_db
def test_real_leaves_out_superusers():
    Person.objects.create_superuser("root@example.org", "pw")
    person = PersonFactory()
    assert list(Person.objects.real()) == [person]


@pytest.mark.django_db
def test_user_manager_refusals():
    with pytest.raises(ValueError, match="The given email must be set"):
        Person.objects.create_user("", "pw")
    with pytest.raises(ValueError, match="Superuser must have is_staff=True."):
        Person.objects.create_superuser("a@example.org", "pw", is_staff=False)
    with pytest.raises(ValueError, match="Superuser must have is_superuser=True."):
        Person.objects.create_superuser("a@example.org", "pw", is_superuser=False)
    user = Person.objects.create_user("Ada@Example.ORG", "pw", first_name="Ada")
    assert (user.email, user.is_staff, user.name) == ("Ada@example.org", False, "Ada")


@pytest.mark.django_db
def test_save_fills_a_blank_name():
    person = Person(email="x@example.org", first_name="Ada", last_name="Lovelace")
    person.save()
    assert person.name == "Ada Lovelace"


@pytest.mark.django_db
def test_clean_messages():
    person = PersonFactory(is_claimed=True)
    person.email = None
    with pytest.raises(ValidationError) as error:
        person.clean()
    assert error.value.message_dict == {
        "email": ["Claimed users cannot remove their email address."]
    }

    person = PersonFactory(links=["not a url"])
    with pytest.raises(ValidationError) as error:
        person.clean()
    assert error.value.message_dict == {"links": ["Invalid URL: not a url"]}

    person = PersonFactory()
    ContributorIdentifier.objects.create(related=person, type_id=ORCID, value="12345")
    with pytest.raises(ValidationError) as error:
        person.clean()
    assert error.value.message_dict == {
        "identifiers": [
            "Invalid ORCID format: 12345. Expected format: 0000-0000-0000-0000"
        ]
    }

    person = PersonFactory(email="x@example.org")
    person.email = "Ada@EXAMPLE.org"
    person.clean()
    assert person.email == "ada@example.org"
    person.email = ""
    person.clean()
    assert person.email is None


@pytest.mark.django_db
def test_the_case_insensitive_email_constraint_names_its_message():
    PersonFactory(email="ada@example.org")
    duplicate = Person(name="Ada", email="ADA@example.org")
    with pytest.raises(ValidationError) as error:
        duplicate.validate_constraints()
    assert "A person with this email address already exists." in str(error.value)
    with pytest.raises(IntegrityError), transaction.atomic():
        Person.objects.create(name="Ada", email="ADA@example.org")


@pytest.mark.django_db
def test_who_may_edit_a_person():
    from django.contrib.auth.models import Group

    from fairdm.portal_roles import PortalRoles

    person = PersonFactory(is_claimed=True)
    ghost = Person.objects.create_unclaimed("Ada", "Lovelace")
    manager = PersonFactory(is_claimed=True)
    group, _ = Group.objects.get_or_create(name=PortalRoles.COMMUNITY_MANAGER.name)
    manager.groups.add(group)

    assert person.is_editable_by(person) is True
    assert person.is_editable_by(AnonymousUser()) is False
    assert person.is_editable_by(PersonFactory()) is False
    assert Contributor(name="x").is_editable_by(person) is False
    assert ghost.is_editable_by(person) is False
    assert ghost.is_editable_by(manager) is True
    assert person.is_editable_by(manager) is False
    assert person.is_editable_by(person) is True
    assert [str(label) for label in manager.portal_roles] == ["Community Manager"]
    assert Contributor.objects.get(pk=person.pk).get_absolute_url().startswith("/")


@pytest.mark.django_db
def test_person_affiliation_helpers():
    person = PersonFactory(first_name="Ada", last_name="Lovelace", name="", profile="")
    person.refresh_from_db()
    gfz = OrganizationFactory(name="GFZ")
    uni = OrganizationFactory(name="University of Potsdam")
    old = OrganizationFactory(name="Old Lab")
    pending = OrganizationFactory(name="Pending Lab")
    Affiliation.objects.create(person=person, organization=uni, type=1)
    Affiliation.objects.create(person=person, organization=gfz, type=1, is_primary=True)
    Affiliation.objects.create(person=person, organization=old, type=1, end_date="2019")
    Affiliation.objects.create(person=person, organization=pending, type=0)

    assert person.primary_affiliation().organization == gfz
    assert person.primary_organization == gfz
    history = person.get_affiliation_history()
    assert [a.organization.name for a in history["current"]] == [
        "GFZ",
        "University of Potsdam",
    ]
    assert [a.organization.name for a in history["past"]] == ["Old Lab"]
    assert {a.organization.name for a in person.current_affiliations()} == {
        "GFZ",
        "University of Potsdam",
    }
    assert person.get_profile_completeness() == {
        "image": False,
        "orcid": False,
        "profile": False,
        "primary_affiliation": True,
        "links": False,
    }
    assert person.get_location_display() == ""
    assert PersonFactory().get_location_display() is None
    gfz.city = "Potsdam"
    gfz.country = "DE"
    gfz.save()
    person = Person.objects.get(pk=person.pk)
    assert person.get_location_display() == "Potsdam, Germany"


@pytest.mark.django_db
def test_name_formats_and_the_given_and_family_aliases():
    person = Person(name="Ada L.", first_name="Ada", last_name="Lovelace")
    assert person.get_full_name_display() == "Ada Lovelace"
    assert person.get_full_name_display("family_given") == "Lovelace, Ada"
    assert person.get_full_name_display("family_initial") == "Lovelace, A."
    assert person.get_full_name_display("initials_family") == "A. Lovelace"
    assert person.get_full_name_display("anything") == "Ada Lovelace"
    assert Person(name="Plato").get_full_name_display() == "Plato"
    assert (person.given, person.family) == ("Ada", "Lovelace")


@pytest.mark.django_db
def test_orcid_icon_and_member_since():
    person = PersonFactory()
    assert person.orcid_is_authenticated is False
    assert person.icon() == "orcid_unauthenticated"
    assert person.member_since is None
    assert PersonFactory(is_claimed=True).member_since is not None
    assert person.portal_roles == []
    assert person.get_provider("orcid") is None
    assert person.as_geojson() is None


@pytest.mark.django_db
def test_for_cards_prefetches_what_a_card_reads(django_assert_num_queries):
    PersonFactory.create_batch(3)
    with django_assert_num_queries(5):
        for person in Person.objects.for_cards():
            person.get_default_identifier()
            _ = person.primary_organization
            _ = person.orcid_is_authenticated
            _ = person.portal_roles


# --------------------------------------------------------------- Organization


def test_organization_fields_declare_the_quoted_values():
    kind = field(Organization, "type")
    assert (kind.max_length, kind.null, kind.blank, kind.db_index) == (
        32,
        True,
        True,
        True,
    )
    assert [c[0] for c in OrganizationType.choices] == [
        "education",
        "funder",
        "healthcare",
        "company",
        "archive",
        "nonprofit",
        "government",
        "facility",
        "other",
    ]
    assert field(Organization, "city").max_length == 255
    assert field(Organization, "location").srid == 4326
    assert (
        field(Organization, "parent").remote_field.related_name == "sub_organizations"
    )
    assert field(Organization, "members").remote_field.through is Affiliation
    assert Organization._meta.default_related_name == "organizations"
    assert Organization.DEFAULT_IDENTIFIER_ICON == "ROR"


@pytest.mark.django_db
def test_organization_summary_location_and_coordinates():
    from django.contrib.gis.geos import Point

    org = OrganizationFactory(
        name="University of Potsdam",
        type="education",
        city="Potsdam",
        country="DE",
        location=Point(13.06, 52.39, srid=4326),
    )
    assert org.summary == "Education · Potsdam, Germany"
    assert org.get_location_display() == "Potsdam, Germany"
    assert (org.lat, org.lon) == (52.39, 13.06)
    assert org.icon() == "organization"
    assert '"type": "Feature"' in org.as_geojson()
    assert Organization(name="X").as_geojson() is None
    assert Organization(name="X").get_location_display() is None
    assert Organization(name="X").summary == ""
    assert Organization(name="X").lat is None
    assert list(Organization.objects.inside((13.0, 52.0, 14.0, 53.0))) == [org]
    assert list(Organization.objects.inside((0.0, 0.0, 1.0, 1.0))) == []
    assert list(
        Organization.objects.within_distance(Point(13.0, 52.4, srid=4326), 10_000)
    ) == [org]
    assert Organization.objects.nearest(Point(13.0, 52.4, srid=4326))[0].distance.m > 0


@pytest.mark.django_db
def test_has_email_at_matches_whole_domains():
    org = Organization(name="X")
    domains = ["example.org"]
    assert org.has_email_at("a@example.org", domains) is True
    assert org.has_email_at("a@mail.example.org", domains) is True
    assert org.has_email_at("a@evil-example.org", domains) is False
    assert org.has_email_at("a@example.org.evil.net", domains) is False
    assert org.has_email_at("a@EXAMPLE.org", domains) is True


@pytest.mark.django_db
def test_domains_come_from_the_stored_record_or_the_parent():
    parent = OrganizationFactory(synced_data={"domains": ["Example.org"]})
    child = OrganizationFactory(parent=parent)
    lone = OrganizationFactory(synced_data={"domains": []})
    assert parent.domains() == ["example.org"]
    assert child.domains() == ["example.org"]
    assert lone.domains() == []


@pytest.mark.django_db
def test_organization_clean_messages():
    parent = OrganizationFactory()
    child = OrganizationFactory(parent=parent)
    parent.parent = child
    with pytest.raises(ValidationError) as error:
        parent.clean()
    assert error.value.message_dict == {
        "parent": [
            "An organization cannot be part of itself or of one of its own "
            "sub-organizations."
        ]
    }
    assert error.value.error_dict["parent"][0].code == "parent_loop"

    org = OrganizationFactory(links=["nope"])
    with pytest.raises(ValidationError) as error:
        org.clean()
    assert error.value.message_dict == {"links": ["Invalid URL: nope"]}

    org = OrganizationFactory()
    ContributorIdentifier.objects.create(related=org, type_id=ROR, value="not-a-ror")
    with pytest.raises(ValidationError) as error:
        org.clean()
    assert error.value.message_dict == {
        "identifiers": ["Invalid ROR format: not-a-ror. Expected format: 0xxxxxx00"]
    }
    ContributorIdentifier.objects.filter(related=org).update(
        value="https://ror.org/04aj4c181"
    )
    org.clean()


@pytest.mark.django_db
def test_hierarchy():
    root = OrganizationFactory(name="Root")
    a = OrganizationFactory(name="A", parent=root)
    b = OrganizationFactory(name="B", parent=root)
    leaf = OrganizationFactory(name="Leaf", parent=a)
    assert root.get_descendant_ids() == {a.pk, b.pk, leaf.pk}
    assert Organization(name="new").get_descendant_ids() == set()
    assert a.get_hierarchy() == {"parent": root, "siblings": [a, b], "children": [leaf]}
    assert root.get_hierarchy()["siblings"] == []


@pytest.mark.django_db
def test_membership_and_ownership():
    org = OrganizationFactory()
    owner = PersonFactory(is_claimed=True)
    admin = PersonFactory(is_claimed=True)
    member = PersonFactory(is_claimed=True)
    outsider = PersonFactory(is_claimed=True)
    pending = PersonFactory(is_claimed=True)
    for person, kind in ((owner, 3), (admin, 2), (member, 1), (pending, 0)):
        Affiliation.objects.create(person=person, organization=org, type=kind)

    assert org.owner() == owner
    assert [m.person for m in org.get_current_memberships()] == [
        owner,
        admin,
        member,
    ]
    assert [org.has_member(p) for p in (owner, member, pending, outsider)] == [
        True,
        True,
        False,
        False,
    ]
    assert [org.is_managed_by(p) for p in (owner, admin, member, outsider)] == [
        True,
        True,
        False,
        False,
    ]
    assert org.has_member(AnonymousUser()) is False
    assert [org.is_editable_by(p) for p in (owner, admin, member, outsider)] == [
        True,
        True,
        False,
        False,
    ]
    assert owner.has_perm("contributors.manage_organization", org) is True
    assert admin.has_perm("contributors.manage_organization", org) is False

    org.transfer_ownership(admin)
    assert org.owner() == admin
    assert Affiliation.objects.get(person=owner, organization=org).type == 2


@pytest.mark.django_db
def test_transfer_ownership_refusals():
    org = OrganizationFactory()
    stranger = PersonFactory(is_claimed=True)
    with pytest.raises(ValidationError) as error:
        org.transfer_ownership(stranger)
    assert error.value.messages == [f"{stranger} is not a member of {org}."]

    for kwargs, person_kwargs, message in (
        (
            {"end_date": "2019"},
            {"is_claimed": True},
            "'s affiliation with {org} has ended.",
        ),
        (
            {"type": 0},
            {"is_claimed": True},
            "'s affiliation with {org} is still pending verification.",
        ),
        ({}, {"is_claimed": False}, " has not claimed their account."),
        ({}, {"is_claimed": True, "is_active": False}, "'s account is deactivated."),
    ):
        person = PersonFactory(**person_kwargs)
        Affiliation.objects.create(
            person=person, organization=org, **({"type": 1} | kwargs)
        )
        with pytest.raises(ValidationError) as error:
            org.transfer_ownership(person)
        assert error.value.messages == [f"{person}" + message.format(org=org)]


@pytest.mark.django_db
def test_record_completeness_and_public_lists():
    org = OrganizationFactory(city="Potsdam", country="DE", profile="")
    assert org.get_record_completeness() == {
        "ror": False,
        "image": False,
        "type": False,
        "location": True,
        "profile": False,
        "links": False,
    }
    owned = ProjectFactory(visibility=Visibility.PUBLIC, owner=org)
    assert list(org.get_public_projects()) == [owned]
    assert org.get_memberships().count() == 0


# ---------------------------------------------------------------- Affiliation


def test_affiliation_fields():
    kind = field(Affiliation, "type")
    assert (kind.default, kind.db_index) == (Affiliation.MembershipType.MEMBER, True)
    assert [(c.value, c.name) for c in Affiliation.MembershipType] == [
        (0, "PENDING"),
        (1, "MEMBER"),
        (2, "ADMIN"),
        (3, "OWNER"),
    ]
    assert [str(c.label) for c in Affiliation.MembershipType] == [
        "Pending",
        "Member",
        "Admin",
        "Owner",
    ]
    assert field(Affiliation, "is_primary").default is False
    assert field(Affiliation, "department").max_length == 255
    assert field(Affiliation, "person").remote_field.related_name == "affiliations"
    assert (
        field(Affiliation, "organization").remote_field.related_name == "affiliations"
    )
    assert [c.name for c in Affiliation._meta.constraints] == [
        "unique_affiliation_person_organization",
        "unique_primary_affiliation_per_person",
    ]
    from fairdm.contrib.contributors.models import OrganizationMember

    assert OrganizationMember is Affiliation


@pytest.mark.django_db
def test_affiliation_save_demotes_the_other_primary_and_clean_refuses_a_repeat():
    person = PersonFactory(name="Ada Lovelace")
    gfz = OrganizationFactory(name="GFZ")
    uni = OrganizationFactory(name="Uni")
    first = Affiliation.objects.create(person=person, organization=gfz, is_primary=True)
    second = Affiliation.objects.create(
        person=person, organization=uni, is_primary=True
    )
    first.refresh_from_db()
    assert (first.is_primary, second.is_primary) == (False, True)
    assert Affiliation.objects.filter(person=person).primary() == second
    assert str(second) == "Ada Lovelace - Uni"

    with pytest.raises(ValidationError) as error:
        Affiliation(person=person, organization=gfz).clean()
    assert error.value.message_dict == {
        "organization": ["Ada Lovelace is already a member of GFZ."]
    }


@pytest.mark.django_db
def test_affiliation_queryset_methods_and_display():
    org = OrganizationFactory()
    owner, admin, member, former = (PersonFactory() for _ in range(4))
    Affiliation.objects.create(person=owner, organization=org, type=3)
    Affiliation.objects.create(person=admin, organization=org, type=2)
    Affiliation.objects.create(person=member, organization=org, type=1)
    ended = Affiliation.objects.create(
        person=former, organization=org, type=3, end_date="2019-05", start_date="2015"
    )

    assert [a.person for a in Affiliation.objects.owners()] == [owner]
    assert {a.person for a in Affiliation.objects.managers()} == {owner, admin}
    assert list(Affiliation.objects.past()) == [ended]
    assert Affiliation.objects.current().count() == 3
    ended.refresh_from_db()
    assert (ended.start_display, ended.end_display) == ("2015", "May 2019")
    assert Affiliation(person=owner, organization=org).start_display == ""


# ------------------------------------------------------ OrganizationRequest


def test_organization_request_fields():
    assert [c[0] for c in OrganizationRequest.Evidence.choices] == [
        "email-domain",
        "word",
    ]
    assert [c[0] for c in OrganizationRequest.GoesTo.choices] == [
        "managers",
        "community",
        "domain",
    ]
    assert [c[0] for c in OrganizationRequest.Status.choices] == [
        "pending",
        "approved",
        "declined",
    ]
    assert field(OrganizationRequest, "status").default == "pending"
    assert field(OrganizationRequest, "evidence").max_length == 16
    assert field(OrganizationRequest, "evidence_detail").max_length == 255
    assert field(OrganizationRequest, "goes_to").max_length == 16
    assert field(OrganizationRequest, "position").max_length == 255
    assert field(OrganizationRequest, "decided_by").remote_field.related_name == "+"
    assert (
        field(OrganizationRequest, "person").remote_field.related_name
        == "organization_requests"
    )
    assert (
        field(OrganizationRequest, "organization").remote_field.related_name
        == "manage_requests"
    )
    assert OrganizationRequest._meta.ordering == ["-added"]
    assert [c.name for c in OrganizationRequest._meta.constraints] == [
        "unique_pending_request_per_person_and_organization"
    ]
    assert [i.name for i in OrganizationRequest._meta.indexes] == [
        "orgrequest_org_status_goes_idx"
    ]


@pytest.mark.django_db
def test_waiting_for_returns_pending_requests_of_one_decider_oldest_first():
    org = OrganizationFactory()
    a, b, c = (PersonFactory() for _ in range(3))
    first = OrganizationRequest.objects.create(
        person=a, organization=org, evidence="word", goes_to="managers"
    )
    second = OrganizationRequest.objects.create(
        person=b, organization=org, evidence="word", goes_to="managers"
    )
    OrganizationRequest.objects.create(
        person=c, organization=org, evidence="word", goes_to="community"
    )
    decided = OrganizationRequest.objects.create(
        person=PersonFactory(),
        organization=org,
        evidence="word",
        goes_to="managers",
        status="approved",
    )

    waiting = OrganizationRequest.objects.waiting_for(
        OrganizationRequest.GoesTo.MANAGERS
    )
    assert list(waiting) == [first, second]
    assert decided not in waiting
    assert str(first) == f"{a} - {org}"
    assert list(a.organization_requests.all()) == [first]
    assert list(org.manage_requests.filter(goes_to="community")) != []

    with pytest.raises(IntegrityError), transaction.atomic():
        OrganizationRequest.objects.create(
            person=a, organization=org, evidence="word", goes_to="managers"
        )


# ------------------------------------------------------------- WithheldProfile


def test_withheld_profile_fields():
    person = field(WithheldProfile, "person")
    assert person.remote_field.related_name == "withheld"
    assert person.remote_field.on_delete.__name__ == "CASCADE"
    assert field(WithheldProfile, "details").default is dict
    by = field(WithheldProfile, "withheld_by")
    assert (by.null, by.blank, by.remote_field.related_name) == (True, True, "+")
    assert by.remote_field.on_delete.__name__ == "SET_NULL"
    assert str(WITHHELD_NAME) == "Name withheld"


@pytest.mark.django_db
def test_withholding_moves_the_details_and_restore_returns_them(core):
    ghost = Person.objects.create_unclaimed(
        "Ada", "Lovelace", profile="Mathematician", links=["https://example.org/ada"]
    )
    ContributorIdentifier.objects.create(
        related=ghost, type_id=ORCID, value="0000-0002-1825-0097"
    )
    ghost.add_to(core)
    decider = PersonFactory(is_claimed=True)

    kept = Withholding(ghost).withhold(decider)

    ghost.refresh_from_db()
    assert ghost.name == "Name withheld"
    assert str(ghost) == "Name withheld"
    assert (ghost.first_name, ghost.last_name, ghost.profile) == ("", "", None)
    assert ghost.identifiers.count() == 0
    assert ghost.contributions.count() == 1
    assert kept.withheld_by == decider
    assert str(kept) == "Name withheld"
    assert ghost.withheld == kept
    assert set(kept.details) == {
        "name",
        "first_name",
        "last_name",
        "alternative_names",
        "profile",
        "links",
        "image",
        "synced_data",
        "identifiers",
    }
    assert kept.details["identifiers"] == [
        {"type": ORCID, "value": "0000-0002-1825-0097"}
    ]

    with pytest.raises(WithholdingRefused, match="already withheld"):
        Withholding(ghost).withhold(decider)

    Withholding(ghost).restore()
    ghost.refresh_from_db()
    assert ghost.name == "Ada Lovelace"
    assert ghost.identifiers.get().value == "0000-0002-1825-0097"
    assert not WithheldProfile.objects.exists()
    with pytest.raises(WithholdingRefused, match="is not withheld"):
        Withholding(ghost).restore()


@pytest.mark.django_db
def test_withholding_refuses_a_profile_somebody_can_sign_in_to():
    claimed = PersonFactory(is_claimed=True)
    with pytest.raises(WithholdingRefused) as error:
        Withholding(claimed).withhold(None)
    assert str(error.value) == (
        "Somebody can sign in to this profile, so its name cannot be withheld."
    )
    assert not WithheldProfile.objects.exists()


@pytest.mark.django_db
def test_restore_refuses_when_an_identifier_is_now_held_elsewhere():
    ghost = Person.objects.create_unclaimed("Ada", "Lovelace")
    ContributorIdentifier.objects.create(
        related=ghost, type_id=ORCID, value="0000-0002-1825-0097"
    )
    Withholding(ghost).withhold(None)
    ContributorIdentifier.objects.create(
        related=PersonFactory(), type_id=ORCID, value="0000-0002-1825-0097"
    )
    with pytest.raises(WithholdingRefused) as error:
        Withholding(ghost).restore()
    assert str(error.value) == (
        "An identifier of this profile is now held by another profile, so its "
        "name cannot be restored."
    )


# ---------------------------------------------------------------- Contribution


@pytest.mark.django_db
def test_contribution_fields_and_choices():
    assert [(c.value, c.name) for c in ContributionLevel] == [
        (1, "VIEW"),
        (2, "EDIT"),
        (3, "MANAGE"),
    ]
    assert field(Contribution, "object_id").max_length == 23
    assert field(Contribution, "in_citation").default is True
    assert field(Contribution, "level").null is True
    assert field(Contribution, "roles").blank is True
    on_delete = field(Contribution, "contributor").remote_field.on_delete
    assert on_delete.__name__ == "PROTECT"
    assert (
        field(Contribution, "contributor").remote_field.related_name == "contributions"
    )
    assert (
        field(Contribution, "affiliation").remote_field.on_delete.__name__ == "SET_NULL"
    )
    assert Contribution._meta.ordering == ["object_id", "order"]
    assert [c.name for c in Contribution._meta.constraints] == [
        "unique_contribution_per_contributor_object"
    ]
    assert [i.name for i in Contribution._meta.indexes] == ["contribution_object_idx"]


@pytest.mark.django_db
def test_add_to_credits_through_crediting_and_adds_roles(core):
    person = PersonFactory()
    org = OrganizationFactory()

    first = Contribution.add_to(person, core, roles=[COLLECTION], affiliation=org)
    again = Contribution.add_to(person, core, roles=[PREPARATION])

    assert again == first
    assert first.level == ContributionLevel.VIEW
    assert first.in_citation is True
    assert first.affiliation == org
    assert {role.uri for role in again.roles.all()} == {COLLECTION, PREPARATION}
    assert first.content_object == core
    assert first.is_person() is True
    assert str(first) == str(person)
    assert repr(first).startswith(f"<{person}: ")
    assert first.get_absolute_url() == person.get_absolute_url()
    with pytest.raises(NoReverseMatch):
        first.get_update_url()
    assert Contribution.add_to(org, core).is_person() is False
    assert Contribution.add_to(org, core).level is None


@pytest.mark.django_db
def test_duplicate_credit_message_and_superuser_refusal(core):
    person = PersonFactory()
    contribution = Contribution.add_to(person, core)
    duplicate = Contribution(
        content_type=contribution.content_type,
        object_id=contribution.object_id,
        contributor=person,
    )
    with pytest.raises(ValidationError) as error:
        duplicate.clean()
    assert error.value.messages == [
        "This contributor is already credited on this object."
    ]

    root = Person.objects.create_superuser("root@example.org", "pw")
    with pytest.raises(ValidationError):
        Crediting(core).credit(root)
    with override_settings(DEBUG=False), pytest.raises(ValueError) as refused:
        Contribution(
            content_type=contribution.content_type,
            object_id="x",
            contributor=root,
        ).save()
    assert str(refused.value).startswith("Superusers cannot be contributors.")


@pytest.mark.django_db
def test_add_to_refuses_a_role_the_record_does_not_offer(core):
    with pytest.raises(ValidationError) as error:
        Contribution.add_to(PersonFactory(), core, roles=["https://example.org/x"])
    assert error.value.error_list[0].code == "role_not_offered"


@pytest.mark.django_db
def test_contribution_queryset_filters(core):
    ada, grace = PersonFactory(), PersonFactory()
    org = OrganizationFactory()
    a = Contribution.add_to(ada, core, roles=[COLLECTION])
    g = Contribution.add_to(grace, core)
    o = Contribution.add_to(org, core)
    g.in_citation = False
    g.save()

    qs = Contribution.objects
    assert set(qs.for_entity(core)) == {a, g, o}
    assert list(qs.by_contributor(ada)) == [a]
    assert list(qs.by_role(COLLECTION)) == [a]
    assert set(qs.cited()) == {a, o}
    assert list(qs.people()) == [a, g]
    assert list(qs.organizations()) == [o]
    a.top()
    assert next(iter(qs.for_entity(core).people())).contributor == ada


# ----------------------------------------------------------- ContributorIdentifier


def test_identifier_fields():
    assert field(ContributorIdentifier, "value").max_length == 255
    assert field(ContributorIdentifier, "value").unique is True
    assert (
        field(ContributorIdentifier, "related").remote_field.on_delete.__name__
        == "CASCADE"
    )
    assert ContributorIdentifier._meta.default_related_name == "identifiers"
    assert [c.name for c in ContributorIdentifier._meta.constraints] == [
        "contributoridentifier_unique_type"
    ]
    assert (
        field(ContributorIdentifier, "type").collection
        == f"{IDENTIFIER_TYPES}/contributor"
    )


@pytest.mark.django_db
def test_identifier_resolver_urls_and_messages():
    person = PersonFactory()
    orcid = ContributorIdentifier.objects.create(
        related=person, type_id=ORCID, value="0000-0002-1825-0097"
    )
    assert orcid.resolver_url == "https://orcid.org/0000-0002-1825-0097"
    assert orcid.get_root_url() == "https://orcid.org/"
    assert person.get_identifier_icon() is not None

    org = OrganizationFactory()
    ror = ContributorIdentifier.objects.create(
        related=org, type_id=ROR, value="04aj4c181"
    )
    assert ror.resolver_url == "https://ror.org/04aj4c181"

    second = ContributorIdentifier(
        related=person, type_id=ORCID, value="0000-0002-1825-0098"
    )
    with pytest.raises(ValidationError) as error:
        second.clean()
    assert error.value.message_dict["type"][0].startswith(
        "This contributor already has an identifier of type"
    )
    taken = ContributorIdentifier(
        related=PersonFactory(), type_id=ORCID, value="0000-0002-1825-0097"
    )
    with pytest.raises(ValidationError) as error:
        taken.clean()
    assert error.value.message_dict == {
        "value": ["The identifier '0000-0002-1825-0097' is already in use."]
    }


@pytest.mark.django_db
def test_the_identifier_types_offered_to_a_contributor():
    concepts = {
        c.uri.rsplit("/", 1)[1] for c in ContributorIdentifier.get_type_concepts()
    }
    assert concepts == {
        "orcid",
        "researcher-id",
        "ror",
        "wikidata",
        "isni",
        "crossref-funder-id",
    }


@pytest.mark.django_db
def test_a_new_identifier_queues_a_sync(
    monkeypatch, django_capture_on_commit_callbacks
):
    queued = []
    from fairdm.contrib.contributors import tasks

    monkeypatch.setattr(
        tasks.sync_contributor_identifier, "delay", lambda pk: queued.append(pk)
    )
    person = PersonFactory()
    with django_capture_on_commit_callbacks(execute=True):
        ident = ContributorIdentifier.objects.create(
            related=person, type_id=ORCID, value="0000-0002-1825-0097"
        )
    assert queued == [ident.pk]
    with django_capture_on_commit_callbacks(execute=True):
        ident.value = "0000-0002-1825-0098"
        ident.save()
    assert queued == [ident.pk, ident.pk]
    with django_capture_on_commit_callbacks(execute=True):
        ident.save()
    assert len(queued) == 2


# -------------------------------------------------------------- profile helpers


def test_profile_helpers():
    assert link_host("https://www.github.com/someone") == "github.com"
    assert link_host("mailto:ada") == "mailto:ada"
    assert language_names(["en", "xx", ""]) == ["English", "xx", ""]
    assert language_names(None) == []
    assert ranked_shares({"Creator": 4, "Editor": 2}) == [
        {"label": "Creator", "count": 4, "percent": 100},
        {"label": "Editor", "count": 2, "percent": 50},
    ]
    assert ranked_shares({}) == []
    assert fill_slots(list(range(12)), 10, reserve=True) == {
        "shown": [0, 1, 2, 3, 4, 5, 6, 7, 8],
        "more": 3,
        "total": 12,
    }
    assert fill_slots(list(range(12)), 10) == {
        "shown": list(range(10)),
        "more": 2,
        "total": 12,
    }
    assert fill_slots([1, 2], 10) == {"shown": [1, 2], "more": 0, "total": 2}
    assert checklist([{"done": True}, {"done": False}]) == {
        "items": [{"done": True}, {"done": False}],
        "done": 1,
        "total": 2,
        "ready": False,
    }
    assert checklist([])["ready"] is True
    jobs = [
        {"name": "old", "at": 1, "live": True},
        {"name": "new", "at": 3, "live": False},
        {"name": "mid", "at": 2, "live": True},
    ]
    assert [
        j["name"]
        for j in active_then_recent(jobs, lambda j: j["at"], lambda j: j["live"])
    ] == ["mid", "old", "new"]
    assert [j["name"] for j in active_then_recent(jobs, lambda j: j["at"])] == [
        "new",
        "mid",
        "old",
    ]


# ---------------------------------------------------------------- profile forms


def test_lines_field_cleans_a_list():
    lines = LinesField(required=False)
    assert lines.clean(" a \n\nb\na\n") == ["a", "b"]
    assert lines.prepare_value(["a", "b"]) == "a\nb"
    assert lines.prepare_value(None) == ""
    assert LinesField().max_entries == 50
    assert LinesField().entry_validator is None

    with pytest.raises(ValidationError) as error:
        LinesField(max_entries=2).clean("a\nb\nc")
    assert error.value.messages == ["Enter no more than 2 lines."]
    assert error.value.error_list[0].code == "too_many"

    with pytest.raises(ValidationError) as error:
        LinesField(entry_validator=link_validator()).clean(
            "https://ok.example\nhttp://no.example"
        )
    assert error.value.error_list[0].code == "invalid_entry"
    assert error.value.messages == ["“http://no.example” is not valid."]

    with pytest.raises(ValidationError) as error:
        LinesField().clean("")
    assert error.value.error_list[0].code == "required"


def test_link_validator_takes_https_only():
    validator = link_validator()
    validator("https://example.org")
    with pytest.raises(ValidationError) as error:
        validator("http://example.org")
    assert error.value.code == "insecure"
    assert error.value.message == (
        "Use the https:// address. Links on profiles must be secure."
    )
    assert MAX_LINKS == 3


def test_language_choices_are_sorted_by_name():
    choices = language_choices()
    names = [name for _, name in choices]
    assert names == sorted(names, key=str.casefold)
    assert ("en", "English") in choices
    assert len(choices) == 184 or len(choices) > 100


def test_the_shipped_forms_and_their_sections():
    assert PersonProfileForm._meta.model is Person
    assert OrganizationProfileForm._meta.model is Organization
    assert PersonProfileForm.Meta.fields == [
        "image",
        "first_name",
        "last_name",
        "name",
        "alternative_names",
        "profile",
        "links",
        "lang",
    ]
    assert OrganizationProfileForm.Meta.fields == [
        "image",
        "name",
        "alternative_names",
        "type",
        "parent",
        "city",
        "country",
        "location",
        "profile",
        "website",
        "links",
    ]
    assert PersonProfileForm.sections == (
        (None, [("first_name", "last_name"), "name", "alternative_names"]),
        ("About you", ["image", "profile", "lang", "links"]),
    )
    assert [str(h) if h else h for h, _ in OrganizationProfileForm.sections] == [
        None,
        "Location",
        "About",
        "Online",
    ]
    assert ProfileForm.sections == ()
    from django.conf import settings

    assert settings.FAIRDM_PROFILE_FORMS == {
        "person": "fairdm.contrib.contributors.forms.profile.PersonProfileForm",
        "organization": "fairdm.contrib.contributors.forms.profile.OrganizationProfileForm",
    }


@pytest.mark.django_db
def test_person_form_labels_and_clean():
    person = PersonFactory(links=["https://a.example", "https://b.example"])
    form = PersonProfileForm(instance=person)
    assert form.helper.form_tag is False
    assert str(form.fields["first_name"].label) == "Given name"
    assert str(form.fields["name"].label) == "Display name"
    assert str(form.fields["profile"].label) == "Biography"
    assert str(form.fields["image"].label) == "Photo"
    assert form.fields["links"].max_entries == 3
    assert form.fields["lang"].choices == language_choices()

    data = {
        "first_name": "Ada",
        "last_name": "Lovelace",
        "name": "Ada Lovelace",
        "lang": ["en", "de", "en"],
        "links": "https://a.example",
        "alternative_names": "",
        "profile": "",
    }
    form = PersonProfileForm(data, instance=person)
    assert form.is_valid(), form.errors
    assert form.cleaned_data["lang"] == ["en", "de"]

    data["links"] = "http://a.example"
    form = PersonProfileForm(data, instance=person)
    assert not form.is_valid()
    assert form.errors["links"] == [
        "“http://a.example” is not valid. Use the https:// address. Links on profiles must be secure."
    ]

    data["links"] = (
        "https://a.example\nhttps://b.example\nhttps://c.example\nhttps://d.example"
    )
    form = PersonProfileForm(data, instance=person)
    assert form.errors["links"] == ["Enter no more than 3 links."]


@pytest.mark.django_db
def test_person_form_layout_names_the_fields():
    form = PersonProfileForm()
    layout = form.get_layout()
    assert layout.fields[1:3] == ["name", "alternative_names"]
    assert [str(f.legend) for f in layout.fields if hasattr(f, "legend")] == [
        "About you"
    ]


@pytest.mark.django_db
def test_a_field_no_section_names_follows_the_last_section():
    class WithPronouns(PersonProfileForm):
        class Meta(PersonProfileForm.Meta):
            fields = [*PersonProfileForm.Meta.fields, "config"]

    layout = WithPronouns().get_layout()
    assert layout.fields[-1] == "config"


@pytest.mark.django_db
def test_organization_form_keeps_the_website_first():
    org = OrganizationFactory(links=["https://a.example", "https://b.example"])
    form = OrganizationProfileForm(instance=org)
    assert form.initial["website"] == "https://a.example"
    assert form.initial["links"] == ["https://b.example"]
    assert str(form.fields["parent"].label) == "Part of"
    assert str(form.fields["location"].label) == "Coordinates"

    data = {
        "name": org.name,
        "website": "https://c.example",
        "links": "https://c.example\nhttps://b.example",
    }
    form = OrganizationProfileForm(data, instance=org)
    assert form.is_valid(), form.errors
    assert form.cleaned_data["links"] == ["https://c.example", "https://b.example"]

    data["website"] = "http://c.example"
    form = OrganizationProfileForm(data, instance=org)
    assert not form.is_valid()
    assert "website" in form.errors


@pytest.mark.django_db
def test_a_form_reports_a_stored_failure_on_a_missing_field_as_non_field():
    person = PersonFactory()
    ContributorIdentifier.objects.create(related=person, type_id=ORCID, value="12345")
    data = {"first_name": "Ada", "last_name": "L", "name": "Ada"}
    form = PersonProfileForm(data, instance=person)
    assert not form.is_valid()
    assert form.non_field_errors() == [
        "Invalid ORCID format: 12345. Expected format: 0000-0000-0000-0000"
    ]


@pytest.mark.django_db
def test_the_update_plugin_reads_the_setting():
    from fairdm.contrib.contributors.plugins.update import (
        Update,
        contributor_is_editable,
    )

    assert Update.shipped_forms == {
        "person": PersonProfileForm,
        "organization": OrganizationProfileForm,
    }
    assert Update.url_path == "update"
    person = PersonFactory(is_claimed=True)

    class Request:
        user = person

    assert contributor_is_editable(Request, person) is True
    assert contributor_is_editable(Request, None) is False


# ---------------------------------------------------------------- the example


@pytest.mark.django_db
def test_a_loans_borrower_is_a_person(core):
    borrower = PersonFactory(is_claimed=True)
    loan = Loan.objects.create(sample=core, borrower=borrower, purpose="Dating")
    assert isinstance(loan.borrower, Person)
    assert list(borrower.loans.all()) == [loan]


# ------------------------------------------------- values the pages quote


REFERENCE = Path(__file__).resolve().parents[2] / "reference"


def page(name):
    return (REFERENCE / f"{name}.md").read_text()


QUOTED_HELP_TEXT = [
    (
        "contributor",
        Contributor,
        [
            "uuid",
            "image",
            "name",
            "alternative_names",
            "profile",
            "links",
            "lang",
            "last_synced",
            "synced_data",
            "sync_status",
            "sync_error",
            "config",
            "added",
            "modified",
        ],
    ),
    ("person", Person, ["email", "is_claimed"]),
    (
        "organization",
        Organization,
        ["type", "members", "parent", "city", "country", "location"],
    ),
    (
        "affiliation",
        Affiliation,
        [
            "person",
            "organization",
            "type",
            "is_primary",
            "start_date",
            "end_date",
            "department",
            "added",
            "modified",
        ],
    ),
    (
        "organization-request",
        OrganizationRequest,
        [
            "person",
            "organization",
            "evidence",
            "evidence_detail",
            "goes_to",
            "position",
            "note",
            "status",
            "decided_by",
            "decided",
            "decision_note",
            "added",
            "modified",
        ],
    ),
    (
        "withheld-profile",
        WithheldProfile,
        ["person", "details", "withheld_by", "added", "modified"],
    ),
    (
        "contribution",
        Contribution,
        [
            "content_type",
            "object_id",
            "contributor",
            "roles",
            "affiliation",
            "level",
            "in_citation",
        ],
    ),
    ("contributor-identifier", ContributorIdentifier, ["type", "related", "value"]),
]


@pytest.mark.parametrize(("name", "model", "names"), QUOTED_HELP_TEXT)
def test_each_page_quotes_the_help_text_its_fields_declare(name, model, names):
    text = page(name)
    assert [n for n in names if str(field(model, n).help_text) not in text] == []


@pytest.mark.django_db
def test_the_contributor_urls_the_page_quotes():
    person = PersonFactory()
    assert person.get_absolute_url() == f"/contributor/{person.uuid}/"
    assert Person.preferences is not None
    assert field(Person, "preferences").editable is False


@pytest.mark.django_db
def test_the_listed_resolver_roots():
    from fairdm.core.vocabularies import (
        CROSSREF_FUNDER_ID,
        ISNI,
        RESEARCHER_ID,
        WIKIDATA,
    )

    person = PersonFactory()
    built = {
        ORCID: "https://orcid.org/x",
        ROR: "https://ror.org/x",
        WIKIDATA: "https://www.wikidata.org/wiki/x",
        CROSSREF_FUNDER_ID: "https://doi.org/x",
    }
    for kind, expected in built.items():
        assert (
            ContributorIdentifier(
                related=person, type_id=kind, value="x"
            ).get_absolute_url()
            == expected
        )
    isni = ContributorIdentifier(
        related=person, type_id=ISNI, value="0000 0001 2345 6789"
    )
    assert isni.get_absolute_url() == "https://isni.org/isni/0000000123456789"
    assert (
        ContributorIdentifier(
            related=person, type_id=RESEARCHER_ID, value="x"
        ).get_absolute_url()
        is None
    )
    assert (
        ContributorIdentifier(
            related=person, type_id=RESEARCHER_ID, value="x"
        ).resolver_url
        is None
    )


@pytest.mark.django_db
def test_the_sync_tasks_limits_and_apply_functions():
    from datetime import date, timedelta

    from fairdm.contrib.contributors import tasks

    sync = tasks.sync_contributor_identifier
    assert (sync.max_retries, sync.rate_limit) == (3, "10/m")
    assert sync.retry_backoff is True

    person = Person(name="", first_name="", last_name="")
    tasks.apply_orcid_record(
        {
            "person": {
                "name": {
                    "given-names": {"value": "Ada"},
                    "family-name": {"value": "Lovelace"},
                }
            }
        },
        person,
    )
    assert (person.name, person.first_name, person.last_name) == (
        "Ada Lovelace",
        "Ada",
        "Lovelace",
    )
    keeps = Person(name="Ada L.")
    tasks.apply_orcid_record(
        {
            "person": {
                "name": {
                    "given-names": {"value": "Ada"},
                    "family-name": {"value": "Lovelace"},
                }
            }
        },
        keeps,
    )
    assert keeps.name == "Ada L."

    queued = []
    tasks.sync_contributor_identifier.delay = lambda pk: queued.append(pk)
    try:
        stale = PersonFactory()
        stale.last_synced = date.today() - timedelta(days=8)
        stale.save()
        fresh = PersonFactory()
        fresh.last_synced = date.today()
        fresh.save()
        never = PersonFactory()
        for who, value in (
            (stale, "0000-0001-0000-0001"),
            (fresh, "0000-0001-0000-0002"),
            (never, "0000-0001-0000-0003"),
        ):
            ContributorIdentifier.objects.create(
                related=who, type_id=ORCID, value=value
            )
        queued.clear()
        assert tasks.refresh_all_contributors() == 2
    finally:
        del tasks.sync_contributor_identifier.delay


@pytest.mark.django_db
def test_the_weekly_refresh_is_seeded_on_monday_at_three():
    from django_celery_beat.models import PeriodicTask

    from fairdm.contrib.contributors.receivers import REFRESH_TASK, seed_refresh_task

    seed_refresh_task()
    task = PeriodicTask.objects.get(task=REFRESH_TASK)
    assert task.name == "Refresh profiles from ORCID and ROR"
    assert (task.crontab.minute, task.crontab.hour, task.crontab.day_of_week) == (
        "0",
        "3",
        "1",
    )


@pytest.mark.django_db
def test_organization_permission_for_superusers_and_deactivated_owners():
    org = OrganizationFactory()
    owner = PersonFactory(is_claimed=True)
    Affiliation.objects.create(person=owner, organization=org, type=3)
    root = Person.objects.create_superuser("root@example.org", "pw")
    assert root.has_perm("contributors.manage_organization", org) is True
    assert AnonymousUser().has_perm("contributors.manage_organization", org) is False
    owner.is_active = False
    owner.save()
    assert owner.has_perm("contributors.manage_organization", org) is False


@pytest.mark.django_db
def test_organization_get_public_datasets_and_associated_records(core):
    org = OrganizationFactory()
    core.dataset.project.owner = org
    core.dataset.project.save()
    assert list(org.get_public_datasets()) == [core.dataset]
    assert [r.pk for r in org.get_associated_records(type(core).__mro__[1])] == [
        core.pk
    ]


@pytest.mark.django_db
def test_credit_helpers_on_records(core):
    person = PersonFactory()
    contribution = core.add_contributor(person, with_roles=[COLLECTION])
    assert contribution.contributor == person
    assert list(core.contributors.cited()) == [contribution]
    assert list(core.contributors.people()) == [contribution]
    assert list(core.dataset.contributors.people()) == []
    assert Contribution.order_with_respect_to is None
    order = field(Contribution, "order")
    assert (order.editable, order.db_index) == (False, True)
    assert Contribution._meta.verbose_name == "contributor"
    for method in ("up", "down", "top", "bottom", "to", "above", "below", "swap"):
        assert hasattr(Contribution, method)


@pytest.mark.django_db
def test_a_role_from_another_vocabulary_is_refused(core):
    contribution = Contribution.add_to(PersonFactory(), core)
    with pytest.raises(ValidationError):
        contribution.roles.add(ORCID)


@pytest.mark.django_db
def test_the_default_credit_for_an_organization_and_a_person(core):
    person, org = PersonFactory(), OrganizationFactory()
    assert Contribution.add_to(person, core, affiliation=org).level == 1
    assert Contribution.add_to(org, core).level is None
    assert Contribution.objects.get(contributor=person).in_citation is True


@pytest.mark.django_db
def test_helpers_on_the_page_examples():
    assert language_names(["en", "de", "xx"]) == ["English", "German", "xx"]
    loans = [
        {"sample": "C-12", "returned": 1, "open": True},
        {"sample": "C-13", "returned": 3, "open": False},
        {"sample": "C-14", "returned": 2, "open": True},
    ]
    assert [
        loan["sample"]
        for loan in active_then_recent(
            loans, lambda loan: loan["returned"], lambda loan: loan["open"]
        )
    ] == ["C-14", "C-12", "C-13"]
    assert ranked_shares({"Collector": 4, "Preparer": 2}) == [
        {"label": "Collector", "count": 4, "percent": 100},
        {"label": "Preparer", "count": 2, "percent": 50},
    ]
    assert fill_slots(list(range(12)), 10) == {
        "shown": [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
        "more": 2,
        "total": 12,
    }
    done = checklist(
        [{"label": "Photo", "done": True}, {"label": "Biography", "done": False}]
    )
    assert (done["done"], done["total"], done["ready"]) == (1, 2, False)


@pytest.mark.django_db
def test_the_update_plugin_attributes_and_form_class():
    from django.utils.module_loading import import_string

    from fairdm.contrib.contributors.plugins.update import Update

    assert str(Update.page_title) == "Edit profile"
    assert str(Update.success_message) == "Your changes were saved."
    assert Update.template_name == "contributors/plugins/update.html"
    assert Update.model is Contributor

    class Fake:
        def __init__(self, organization):
            self.base_object = (
                Organization(name="x") if organization else Person(name="y")
            )

    for organization, kind in ((False, "person"), (True, "organization")):
        view = Update()
        view.base_object = Fake(organization).base_object
        assert view.get_form_class() is Update.shipped_forms[kind]
        assert str(view.get_page_title()) == (
            "Edit organization" if organization else "Edit profile"
        )

    with override_settings(
        FAIRDM_PROFILE_FORMS={"person": f"{__name__}.CustomPersonForm"}
    ):
        view = Update()
        view.base_object = Person(name="y")
        assert view.get_form_class() is import_string(f"{__name__}.CustomPersonForm")
        view.base_object = Organization(name="x")
        assert view.get_form_class() is OrganizationProfileForm


class CustomPersonForm(PersonProfileForm):
    pass


@pytest.mark.django_db
def test_the_person_form_keeps_more_links_than_the_limit_when_they_are_stored():
    links = [f"https://{n}.example" for n in range(4)]
    form = PersonProfileForm(instance=PersonFactory(links=links))
    assert form.fields["links"].max_entries == 4
    assert LinesField().widget.attrs["rows"] == 4


@pytest.mark.django_db
def test_the_organization_form_refuses_a_parent_beneath_it():
    root = OrganizationFactory(name="Root")
    child = OrganizationFactory(name="Child", parent=root)
    form = OrganizationProfileForm({"name": "Root", "parent": child.pk}, instance=root)
    assert not form.is_valid()
    assert "parent" in form.errors


def test_the_photo_help_text_names_the_size():
    form = PersonProfileForm()
    assert str(form.fields["image"].help_text) == "JPEG, PNG or WebP, up to 5 MB."
    assert str(OrganizationProfileForm().fields["image"].label) == "Logo"
