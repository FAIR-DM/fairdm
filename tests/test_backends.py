"""Tests for the permission backends."""

import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.models import AnonymousUser, Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.urls import reverse
from guardian.shortcuts import assign_perm
from partial_dates import PartialDate

from fairdm.backends import PortalRolePermissionBackend, RecordLevelBackend
from fairdm.contributors.choices import ContributionLevel
from fairdm.contributors.models import Affiliation, Organization, Person
from fairdm.factories import (
    ContributionFactory,
    DatasetFactory,
    OrganizationFactory,
    PersonFactory,
)
from fairdm.portal_roles import PortalRoles


def stored_permission(app_label, codename):
    return Permission.objects.get(content_type__app_label=app_label, codename=codename)


@pytest.mark.django_db
class TestPortalRoleBackend:
    def test_a_model_level_permission_held_through_a_shipped_role_answers_for_a_record(
        self,
    ):
        person = PersonFactory()
        group = Group.objects.get(name=PortalRoles.DATA_CURATOR.name)
        person.groups.add(group)
        dataset = DatasetFactory()

        assert person.has_perm("dataset.change_dataset", dataset)

    def test_a_person_without_the_permission_answers_false(self):
        person = PersonFactory()
        dataset = DatasetFactory()

        assert not person.has_perm("dataset.change_dataset", dataset)

    def test_a_permission_granted_directly_to_the_person_is_refused(self):
        person = PersonFactory()
        person.user_permissions.add(stored_permission("dataset", "change_dataset"))
        dataset = DatasetFactory()

        assert not person.has_perm("dataset.change_dataset", dataset)

    def test_a_permission_held_through_a_group_the_portal_invented_is_refused(self):
        person = PersonFactory()
        group = Group.objects.create(name="A Group The Portal Made Up")
        group.permissions.add(stored_permission("dataset", "change_dataset"))
        person.groups.add(group)
        dataset = DatasetFactory()

        assert not person.has_perm("dataset.change_dataset", dataset)

    def test_an_anonymous_user_answers_false(self):
        dataset = DatasetFactory()
        backend = PortalRolePermissionBackend()

        assert (
            backend.has_perm(AnonymousUser(), "dataset.change_dataset", dataset)
            is False
        )

    def test_a_deactivated_account_answers_false(self):
        person = PersonFactory(is_active=False)
        person.user_permissions.add(stored_permission("dataset", "change_dataset"))
        dataset = DatasetFactory()

        assert person.has_perm("dataset.change_dataset", dataset) is False

    def test_a_permission_held_for_one_model_does_not_answer_for_another(self):
        person = PersonFactory()
        group = Group.objects.get(name=PortalRoles.DATA_CURATOR.name)
        person.groups.add(group)
        organization = OrganizationFactory()

        assert not person.has_perm("contributors.change_organization", organization)

    def test_a_permission_string_with_no_app_label_answers_false_rather_than_raising(
        self,
    ):
        person = PersonFactory()
        dataset = DatasetFactory()

        assert person.has_perm("change_dataset", dataset) is False

    def test_has_perm_with_no_object_answers_false_from_this_backend_directly(self):
        # The backend must answer False itself, or the chain recurses into
        # user.has_perm(perm).
        person = PersonFactory()
        person.user_permissions.add(stored_permission("dataset", "change_dataset"))
        backend = PortalRolePermissionBackend()

        assert backend.has_perm(person, "dataset.change_dataset", None) is False


@pytest.mark.django_db
class TestImportGatePermission:
    # The import gate asks has_perm(f"{app_label}.import_data", instance), the dotted
    # spelling this backend requires. A bare codename is refused by design.
    def test_a_data_curator_is_admitted_to_import_on_a_dataset_they_did_not_create(
        self,
    ):
        curator = PersonFactory()
        curator.groups.add(Group.objects.get(name=PortalRoles.DATA_CURATOR.name))
        dataset = DatasetFactory()

        assert curator.has_perm("dataset.import_data", dataset)

    def test_a_person_holding_nothing_is_refused_import(self):
        person = PersonFactory()
        dataset = DatasetFactory()

        assert not person.has_perm("dataset.import_data", dataset)

    def test_a_contributor_holding_the_object_level_row_is_admitted_to_import(self):
        contributor = PersonFactory()
        dataset = DatasetFactory()
        ContributionFactory(
            content_object=dataset,
            contributor=contributor,
            level=ContributionLevel.EDIT,
        )

        assert contributor.has_perm("dataset.import_data", dataset)


@pytest.mark.django_db
class TestReachesEveryRecord:
    def test_a_superuser_reaches_every_record(self):
        assert PortalRoles.reaches_every_record(
            PersonFactory(is_superuser=True), "dataset.change_dataset"
        )

    def test_a_right_held_through_a_shipped_role_does(self):
        person = PersonFactory()
        person.groups.add(Group.objects.get(name=PortalRoles.DATA_CURATOR.name))

        assert PortalRoles.reaches_every_record(person, "dataset.change_dataset")

    def test_a_right_the_role_does_not_hold_does_not(self):
        person = PersonFactory()
        person.groups.add(Group.objects.get(name=PortalRoles.COMMUNITY_MANAGER.name))

        assert not PortalRoles.reaches_every_record(person, "dataset.change_dataset")

    def test_a_right_held_through_a_group_the_portal_made_up_does_not(self):
        person = PersonFactory()
        group = Group.objects.create(name="A Group The Portal Made Up")
        group.permissions.add(stored_permission("dataset", "change_dataset"))
        person.groups.add(group)

        assert not PortalRoles.reaches_every_record(person, "dataset.change_dataset")

    def test_a_visitor_does_not(self):
        assert not PortalRoles.reaches_every_record(
            AnonymousUser(), "dataset.change_dataset"
        )


User = get_user_model()


@pytest.mark.django_db
class TestAssignOrganizationOwner:
    def test_owner_affiliation_grants_manage_permission(self, organization, person):
        affiliation = Affiliation.objects.create(
            person=person,
            organization=organization,
            type=Affiliation.MembershipType.OWNER,
            is_primary=True,
        )

        assert person.has_perm("manage_organization", organization)

    def test_removing_owner_type_revokes_permission(
        self, organization, owner_affiliation
    ):
        person = owner_affiliation.person

        assert person.has_perm("manage_organization", organization)

        owner_affiliation.refresh_from_db()
        owner_affiliation.type = Affiliation.MembershipType.MEMBER
        owner_affiliation.save()

        assert not person.has_perm("manage_organization", organization)

    def test_multiple_owners_allowed(self, organization, person):
        person2 = PersonFactory(
            email="second@example.com",
            first_name="Second",
            last_name="Owner",
        )

        aff1 = Affiliation.objects.create(
            person=person,
            organization=organization,
            type=Affiliation.MembershipType.OWNER,
            is_primary=False,
        )
        aff2 = Affiliation.objects.create(
            person=person2,
            organization=organization,
            type=Affiliation.MembershipType.OWNER,
            is_primary=False,
        )

        person_fresh = Person.objects.get(pk=person.pk)
        person2_fresh = Person.objects.get(pk=person2.pk)

        assert person_fresh.has_perm("manage_organization", organization)
        assert person2_fresh.has_perm("manage_organization", organization)


@pytest.mark.django_db
class TestOwnershipIsScoped:
    def test_owner_of_one_organization_holds_nothing_on_another(self, person):
        from fairdm.factories import OrganizationFactory

        owned_org = OrganizationFactory(name="Owned University")
        other_org = OrganizationFactory(name="Unrelated University")

        Affiliation.objects.create(
            person=person,
            organization=owned_org,
            type=Affiliation.MembershipType.OWNER,
            is_primary=True,
        )

        assert person.has_perm("manage_organization", owned_org)
        assert not person.has_perm("manage_organization", other_org)


@pytest.mark.django_db
class TestOwnershipDemotion:
    def test_no_guardian_row_is_ever_written_across_promotion_and_demotion(
        self, organization, person
    ):
        from guardian.models import UserObjectPermission

        def guardian_rows_for_organization():
            content_type = ContentType.objects.get_for_model(Organization)
            return UserObjectPermission.objects.filter(
                content_type=content_type, object_pk=str(organization.pk)
            )

        affiliation = Affiliation.objects.create(
            person=person,
            organization=organization,
            type=Affiliation.MembershipType.OWNER,
            is_primary=True,
        )

        assert person.has_perm("manage_organization", organization)
        assert not guardian_rows_for_organization().exists()

        affiliation.type = Affiliation.MembershipType.MEMBER
        affiliation.save()

        assert not person.has_perm("manage_organization", organization)
        assert not guardian_rows_for_organization().exists()


@pytest.mark.django_db
class TestNonOwnerCannotEdit:
    def test_non_owner_lacks_permission(self, organization, person):
        Affiliation.objects.create(
            person=person,
            organization=organization,
            type=Affiliation.MembershipType.MEMBER,
            is_primary=False,
        )

        assert not person.has_perm("manage_organization", organization)

    def test_anonymous_user_cannot_manage(self, client, organization):
        from django.contrib.auth.models import AnonymousUser

        anon_user = AnonymousUser()

        assert not anon_user.has_perm("manage_organization", organization)


@pytest.mark.django_db
class TestTransferOwnership:
    def test_transfer_ownership_preserves_history(
        self, organization, owner_affiliation
    ):
        old_owner = owner_affiliation.person

        owner_affiliation.end_date = PartialDate.fromisoformat("2026-02-18")
        owner_affiliation.save()

        new_owner = PersonFactory(
            email="newowner2@example.com",
            first_name="New",
            last_name="Owner2",
        )

        new_affiliation = Affiliation.objects.create(
            person=new_owner,
            organization=organization,
            type=Affiliation.MembershipType.OWNER,
            is_primary=True,
            start_date=PartialDate.fromisoformat("2026-02-18"),
        )

        assert organization.affiliations.filter(person=old_owner).exists()
        assert organization.affiliations.filter(person=new_owner).exists()

        # Preserving history is not enough on its own: the end date must also
        # end the rights the OWNER type would otherwise still confer.
        old_owner = Person.objects.get(pk=old_owner.pk)
        assert not old_owner.has_perm("contributors.manage_organization", organization)


@pytest.mark.django_db
class TestAdminOverrideAccess:
    def test_staff_without_permission_cannot_edit(self, organization):
        staff_user = PersonFactory(
            email="staff@example.com",
            first_name="Staff",
            last_name="User",
            is_staff=True,
        )

        assert not staff_user.has_perm("manage_organization", organization)


@pytest.mark.django_db
class TestDeactivatedOwner:
    def test_deactivated_owner_cannot_manage_the_organization(
        self, organization, owner_affiliation
    ):
        person = owner_affiliation.person
        assert person.has_perm("manage_organization", organization)

        person.is_active = False
        person.save(update_fields=["is_active"])

        person = Person.objects.get(pk=person.pk)
        assert not person.has_perm("manage_organization", organization)
        assert not person.has_perm("contributors.manage_organization", organization)

    def test_reactivating_restores_management(self, organization, owner_affiliation):
        person = owner_affiliation.person
        person.is_active = False
        person.save(update_fields=["is_active"])

        person.is_active = True
        person.save(update_fields=["is_active"])

        person = Person.objects.get(pk=person.pk)
        assert person.has_perm("manage_organization", organization)


@pytest.mark.django_db
class TestEndedOwnershipRevokesPermission:
    def test_owner_affiliation_with_a_past_end_date_grants_nothing(
        self, organization, owner_affiliation
    ):
        person = owner_affiliation.person
        assert person.has_perm("manage_organization", organization)

        owner_affiliation.end_date = PartialDate.fromisoformat("2020-01-01")
        owner_affiliation.save()

        person = Person.objects.get(pk=person.pk)
        assert not person.has_perm("manage_organization", organization)
        assert not person.has_perm("contributors.manage_organization", organization)


@pytest.mark.django_db
class TestStoredGuardianGrantNeverHonoured:
    def test_stored_grant_confers_nothing_without_an_owner_affiliation(
        self, organization, person
    ):
        org_ct = ContentType.objects.get_for_model(Organization)
        Permission.objects.get_or_create(
            content_type=org_ct,
            codename="manage_organization",
            defaults={"name": "Can manage organization"},
        )
        assign_perm("manage_organization", person, organization)

        person = Person.objects.get(pk=person.pk)
        assert not person.has_perm("manage_organization", organization)
        assert not person.has_perm("contributors.manage_organization", organization)

    def test_superuser_still_passes_with_no_affiliation_or_stored_grant(
        self, organization, superuser
    ):
        assert superuser.has_perm("manage_organization", organization)
        assert superuser.has_perm("contributors.manage_organization", organization)


def _holder_of(*role_names, email):
    from django.contrib.auth.models import Group

    from fairdm.portal_roles import PortalRoles

    PortalRoles.reconcile()
    person = PersonFactory(email=email, is_active=True)
    for role_name in role_names:
        person.groups.add(Group.objects.get(name=role_name))
    return person


@pytest.mark.django_db
class TestDataCuratorPortalPages:
    def _private_dataset_with_sample(self):
        from demo.factories import RockSampleFactory
        from fairdm.factories import DatasetFactory
        from fairdm.utils.choices import Visibility

        dataset = DatasetFactory(visibility=Visibility.PRIVATE)
        sample = RockSampleFactory(dataset=dataset)
        return dataset, sample

    def test_can_view_and_change_another_teams_private_dataset(self, client):
        from fairdm.portal_roles import PortalRoles

        dataset, _sample = self._private_dataset_with_sample()
        curator = _holder_of(PortalRoles.DATA_CURATOR.name, email="curator@example.com")

        assert curator.has_perm("dataset.view_dataset", dataset)
        assert curator.has_perm("dataset.change_dataset", dataset)

        client.force_login(curator)
        response = client.get(reverse("dataset:edit", kwargs={"uuid": dataset.uuid}))
        assert response.status_code == 200

    def test_can_view_and_change_the_datasets_sample(self, client):
        from fairdm.portal_roles import PortalRoles

        _dataset, sample = self._private_dataset_with_sample()
        curator = _holder_of(
            PortalRoles.DATA_CURATOR.name, email="curator2@example.com"
        )

        client.force_login(curator)
        response = client.get(reverse("sample:edit", kwargs={"uuid": sample.uuid}))

        assert response.status_code == 200


@pytest.mark.django_db
class TestCommunityManagerPortalRights:
    def test_can_change_a_person_and_an_organisation(self, organization):
        from fairdm.portal_roles import PortalRoles

        manager = _holder_of(
            PortalRoles.COMMUNITY_MANAGER.name, email="manager@example.com"
        )
        other_person = PersonFactory(email="managed@example.com")

        assert manager.has_perm("contributors.change_person", other_person)
        assert manager.has_perm("contributors.change_organization", organization)

    def test_cannot_change_a_dataset(self):
        from fairdm.factories import DatasetFactory
        from fairdm.portal_roles import PortalRoles

        manager = _holder_of(
            PortalRoles.COMMUNITY_MANAGER.name, email="manager2@example.com"
        )
        dataset = DatasetFactory()

        assert not manager.has_perm("dataset.change_dataset", dataset)

    def test_cannot_delete_a_person(self):
        from fairdm.portal_roles import PortalRoles

        manager = _holder_of(
            PortalRoles.COMMUNITY_MANAGER.name, email="manager3@example.com"
        )
        other_person = PersonFactory(email="managed2@example.com")

        assert not manager.has_perm("contributors.delete_person", other_person)


@pytest.mark.django_db
class TestPortalRoleRightsOnAPerson:
    def _manager(self):
        return _holder_of(
            PortalRoles.COMMUNITY_MANAGER.name, email="manager-obj@example.com"
        )

    def test_no_right_on_a_superuser_another_role_holder_or_oneself(self):
        manager = self._manager()
        root = PersonFactory(email="root-obj@example.com", is_superuser=True)
        curator = _holder_of(PortalRoles.DATA_CURATOR.name, email="cur-obj@example.com")

        assert not manager.has_perm("contributors.change_person", root)
        assert not manager.has_perm("contributors.change_person", curator)
        assert not manager.has_perm("contributors.change_person", manager)

    def test_a_superuser_still_holds_every_right_on_a_role_holder(self, superuser):
        assert superuser.has_perm("contributors.change_person", self._manager())

    def test_no_right_on_ones_own_credit_but_one_on_somebody_elses(self):
        manager = self._manager()
        own = ContributionFactory(contributor=manager, content_object=DatasetFactory())
        theirs = ContributionFactory(
            contributor=PersonFactory(email="credited@example.com"),
            content_object=DatasetFactory(),
        )

        assert not manager.has_perm("contributors.change_contribution", own)
        assert manager.has_perm("contributors.change_contribution", theirs)

    def test_the_right_on_an_organisation_is_not_narrowed(self, organization):
        assert self._manager().has_perm(
            "contributors.change_organization", organization
        )


@pytest.mark.django_db
class TestAPersonHoldingTwoRolesHoldsBothSets:
    def test_holds_both_data_curator_and_community_manager_rights(self, organization):
        from fairdm.factories import DatasetFactory
        from fairdm.portal_roles import PortalRoles

        person = _holder_of(
            PortalRoles.DATA_CURATOR.name,
            PortalRoles.COMMUNITY_MANAGER.name,
            email="both-roles@example.com",
        )
        dataset = DatasetFactory()
        other_person = PersonFactory(email="managed3@example.com")

        assert person.has_perm("dataset.change_dataset", dataset)
        assert person.has_perm("contributors.change_person", other_person)
        assert person.has_perm("contributors.change_organization", organization)


VIEW, EDIT, MANAGE = 1, 2, 3

#: ``(kind, permission, level held, allowed)``: each level the table asks for, at and
#: just below it, on a dataset, then one case for each other kind.
LEVEL_CASES = [
    ("dataset", "view_dataset", VIEW, True),
    ("dataset", "change_dataset", VIEW, False),
    ("dataset", "change_dataset", EDIT, True),
    ("dataset", "delete_dataset", EDIT, False),
    ("dataset", "delete_dataset", MANAGE, True),
    ("project", "delete_project", EDIT, False),
    ("sample", "change_sample", EDIT, True),
    ("measurement", "delete_measurement", EDIT, False),
]


@pytest.fixture
def holder(db):
    """A person who can sign in and is listed nowhere."""
    return PersonFactory(is_active=True, is_claimed=True, password="x")


def asked(user):
    """Return the user as the database holds them, so no cached answer is reused."""
    return Person.objects.get(pk=user.pk)


@pytest.mark.django_db
class TestRecordLevelBackend:
    @pytest.mark.parametrize(("kind", "action", "level", "allowed"), LEVEL_CASES)
    def test_a_permission_is_granted_at_its_level_and_above_and_refused_below(
        self, record_chain, grant, holder, kind, action, level, allowed
    ):
        record = getattr(record_chain, kind)
        grant(record, holder, level)

        assert asked(holder).has_perm(f"{kind}.{action}", record) is allowed

    def test_a_permission_the_table_does_not_know_is_refused(
        self, record_chain, grant, holder
    ):
        grant(record_chain.dataset, holder, MANAGE)

        assert not asked(holder).has_perm("dataset.fly_dataset", record_chain.dataset)

    def test_a_registered_sample_type_answers_as_the_core_model(
        self, record_chain, grant, holder
    ):
        grant(record_chain.sample, holder, EDIT)
        person = asked(holder)

        assert person.has_perm("demo.view_rocksample", record_chain.sample)
        assert person.has_perm("demo.change_rocksample", record_chain.sample)
        assert not person.has_perm("demo.delete_rocksample", record_chain.sample)

    def test_a_registered_measurement_type_answers_as_the_core_model(
        self, record_chain, grant, holder
    ):
        grant(record_chain.measurement, holder, VIEW)
        person = asked(holder)

        assert person.has_perm("demo.view_examplemeasurement", record_chain.measurement)
        assert not person.has_perm(
            "demo.change_examplemeasurement", record_chain.measurement
        )

    def test_a_subtype_permission_naming_another_model_is_refused(
        self, record_chain, grant, holder
    ):
        grant(record_chain.sample, holder, MANAGE)

        assert not asked(holder).has_perm(
            "demo.view_examplemeasurement", record_chain.sample
        )

    def test_a_level_on_a_dataset_reaches_its_samples_and_measurements(
        self, record_chain, grant, holder
    ):
        grant(record_chain.other_dataset, holder, EDIT)
        person = asked(holder)

        assert person.has_perm(
            "measurement.change_measurement", record_chain.measurement
        )
        assert not person.has_perm("sample.view_sample", record_chain.sample)
        assert not person.has_perm("dataset.view_dataset", record_chain.dataset)

    def test_a_person_listed_on_a_dataset_opens_it_and_not_a_private_project(
        self, record_chain, grant, holder
    ):
        from fairdm.utils.choices import Visibility

        record_chain.project.visibility = Visibility.PRIVATE
        record_chain.project.save()
        grant(record_chain.dataset, holder, VIEW)
        person = asked(holder)

        assert person.has_perm("dataset.view_dataset", record_chain.dataset)
        assert not person.has_perm("project.view_project", record_chain.project)

    def test_a_stored_guardian_row_on_a_core_record_grants_nothing(
        self, record_chain, holder
    ):
        from fairdm.core.utils import assign_perm

        record = record_chain.dataset
        assign_perm("dataset.view_dataset", holder, record)
        assign_perm("dataset.change_dataset", holder, record)

        person = asked(holder)
        assert not person.has_perm("dataset.view_dataset", record)
        assert not person.has_perm("dataset.change_dataset", record)

    def test_a_stored_guardian_row_on_a_dataset_no_longer_reaches_its_sample(
        self, record_chain, holder
    ):
        from fairdm.core.utils import assign_perm

        assign_perm("dataset.change_dataset", holder, record_chain.dataset)

        assert not asked(holder).has_perm("sample.change_sample", record_chain.sample)

    def test_a_stored_guardian_row_still_works_on_an_organization(
        self, organization, holder
    ):
        from guardian.shortcuts import assign_perm as guardian_assign_perm

        guardian_assign_perm("contributors.change_organization", holder, organization)

        assert asked(holder).has_perm("contributors.change_organization", organization)

    def test_an_organizations_members_and_owner_gain_nothing(
        self, record_chain, holder
    ):
        from fairdm.factories import OrganizationFactory

        organization = OrganizationFactory()
        Affiliation.objects.create(
            person=holder,
            organization=organization,
            type=Affiliation.MembershipType.OWNER,
            is_primary=True,
        )
        from fairdm.contributors.services.crediting import Crediting

        Crediting(record_chain.dataset).add(organization)

        assert not asked(holder).has_perm("dataset.view_dataset", record_chain.dataset)

    def test_a_person_listed_with_no_level_is_granted_nothing(
        self, record_chain, grant, holder
    ):
        grant(record_chain.dataset, holder, None)

        assert not asked(holder).has_perm("dataset.view_dataset", record_chain.dataset)

    def test_a_question_with_no_record_is_left_to_the_other_backends(
        self, record_chain, grant, holder
    ):
        grant(record_chain.dataset, holder, MANAGE)

        assert RecordLevelBackend().has_perm(holder, "dataset.view_dataset") is False
        assert not asked(holder).has_perm("dataset.view_dataset")

    def test_a_question_about_a_person_is_left_to_the_other_backends(self, holder):
        assert (
            RecordLevelBackend().has_perm(holder, "contributors.view_person", holder)
            is False
        )
