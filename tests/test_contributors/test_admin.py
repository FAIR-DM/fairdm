"""Tests for the contributor admin workflows."""

import pytest
from django.contrib import admin
from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType
from django.contrib.messages import get_messages
from django.test import RequestFactory
from django.urls import reverse

from fairdm.contributors.models import (
    Affiliation,
    Organization,
    Person,
    WithheldProfile,
)
from fairdm.factories import PersonFactory


@pytest.mark.django_db
class TestPersonAdminClaimFilter:
    def test_the_changelist_is_narrowed_by_the_claim_filter(
        self, admin_client, person, unclaimed_person
    ):
        url = reverse("admin:contributors_person_changelist")
        response = admin_client.get(url, {"is_claimed": "unclaimed"})

        listed = {listed.pk for listed in response.context["cl"].result_list}
        assert unclaimed_person.pk in listed
        assert person.pk not in listed


@pytest.mark.django_db
class TestClaimStatusFilter:
    @pytest.fixture
    def ghost(self):
        from fairdm.factories import PersonFactory

        return PersonFactory(email=None, is_claimed=False, is_active=True)

    @pytest.fixture
    def invited(self):
        from fairdm.factories import PersonFactory

        return PersonFactory(
            email="invited@example.org", is_claimed=False, is_active=True
        )

    @pytest.fixture
    def claimed(self):
        from fairdm.factories import PersonFactory

        return PersonFactory(
            email="claimed-state@example.org", is_claimed=True, is_active=True
        )

    @pytest.fixture
    def inactive_claimed(self):
        from fairdm.factories import PersonFactory

        return PersonFactory(
            email="inactive@example.org", is_claimed=True, is_active=False
        )

    def _claim_filter(self, value):
        from fairdm.contributors.admin import ClaimedStatusFilter

        return ClaimedStatusFilter(
            request=None,
            params={"is_claimed": [value]},
            model=Person,
            model_admin=None,
        )

    def _states(self, ghost, invited, claimed, inactive_claimed):
        """Scope the queryset to just the four fixtures under test."""
        return Person.objects.filter(
            pk__in=[ghost.pk, invited.pk, claimed.pk, inactive_claimed.pk]
        )

    def test_claimed_bucket_holds_only_the_claimed_and_active_state(
        self, ghost, invited, claimed, inactive_claimed
    ):
        filter_instance = self._claim_filter("claimed")
        queryset = self._states(ghost, invited, claimed, inactive_claimed)
        result = {p.pk for p in filter_instance.queryset(None, queryset)}

        assert result == {claimed.pk}

    def test_unclaimed_bucket_holds_ghost_invited_and_inactive_states(
        self, ghost, invited, claimed, inactive_claimed
    ):
        filter_instance = self._claim_filter("unclaimed")
        queryset = self._states(ghost, invited, claimed, inactive_claimed)
        result = {p.pk for p in filter_instance.queryset(None, queryset)}

        assert result == {ghost.pk, invited.pk, inactive_claimed.pk}


@pytest.mark.django_db
class TestOrganizationAdminRORSync:
    def test_the_sync_action_stores_the_record_of_each_selected_organization(
        self, admin_client, organization, ror_identifier, registry_network, recorded
    ):
        registry_network.answer(
            "https://api.ror.org/v2/organizations/02nr0ka47", recorded("ror-record")
        )

        response = admin_client.post(
            reverse("admin:contributors_organization_changelist"),
            {"action": "sync_from_ror", "_selected_action": [organization.pk]},
            follow=True,
        )

        assert response.status_code == 200
        organization.refresh_from_db()
        assert organization.synced_data == recorded("ror-record")

    # FS-005 US-13 scenario 3
    def test_the_sync_action_leaves_an_organization_that_does_not_follow_ror_alone(
        self, admin_client, organization, ror_identifier, registry_network
    ):
        organization.ror_sync = False
        organization.save()

        response = admin_client.post(
            reverse("admin:contributors_organization_changelist"),
            {"action": "sync_from_ror", "_selected_action": [organization.pk]},
            follow=True,
        )

        assert response.status_code == 200
        assert registry_network.calls == []
        organization.refresh_from_db()
        assert not organization.synced_data


@pytest.mark.django_db
class TestOwnershipTransferAction:
    def _post_transfer(self, admin_client, organization, new_owner):
        url = reverse("admin:contributors_organization_changelist")
        return admin_client.post(
            url,
            {
                "action": "transfer_ownership_action",
                "_selected_action": [organization.pk],
                "new_owner": new_owner.uuid,
            },
        )

    def test_action_transfers_ownership_rather_than_instructing(
        self, admin_client, organization, owner_affiliation
    ):
        from fairdm.factories import AffiliationFactory, PersonFactory

        incumbent = owner_affiliation.person
        successor = AffiliationFactory(
            person=PersonFactory(
                email="successor@example.com", is_active=True, is_claimed=True
            ),
            organization=organization,
            type=Affiliation.MembershipType.MEMBER,
        ).person

        response = self._post_transfer(admin_client, organization, successor)

        assert response.status_code in (200, 302)
        owner_affiliation.refresh_from_db()
        assert owner_affiliation.type == Affiliation.MembershipType.ADMIN
        assert organization.affiliations.get(person=successor).type == (
            Affiliation.MembershipType.OWNER
        )

        messages_text = " ".join(str(m) for m in get_messages(response.wsgi_request))
        assert "use the member management inline" not in messages_text
        assert successor.name in messages_text

    def test_action_is_refused_without_the_object_level_right(
        self, organization, owner_affiliation, client
    ):
        from django.contrib.auth.models import Permission
        from django.contrib.contenttypes.models import ContentType

        from fairdm.contributors.models import Organization
        from fairdm.factories import AffiliationFactory, PersonFactory

        incumbent = owner_affiliation.person
        successor = AffiliationFactory(
            person=PersonFactory(email="unauthorized-successor@example.com"),
            organization=organization,
            type=Affiliation.MembershipType.MEMBER,
        ).person

        acting_user = PersonFactory(email="acting-staff@example.com", is_staff=True)
        change_perm = Permission.objects.get(
            content_type=ContentType.objects.get_for_model(Organization),
            codename="change_organization",
        )
        acting_user.user_permissions.add(change_perm)
        assert not acting_user.has_perm(
            "contributors.manage_organization", organization
        )

        client.force_login(acting_user)
        response = self._post_transfer(client, organization, successor)

        assert response.status_code in (200, 302)
        owner_affiliation.refresh_from_db()
        assert owner_affiliation.type == Affiliation.MembershipType.OWNER
        assert organization.affiliations.get(person=successor).type == (
            Affiliation.MembershipType.MEMBER
        )
        assert incumbent.has_perm("manage_organization", organization)

        messages_text = " ".join(str(m) for m in get_messages(response.wsgi_request))
        assert "don't have permission" in messages_text


def _grant(user, model, codename):
    """Add exactly one named model permission to a user."""
    permission = Permission.objects.get(
        content_type=ContentType.objects.get_for_model(model), codename=codename
    )
    user.user_permissions.add(permission)


@pytest.mark.django_db
class TestAffiliationFormBlocksUnauthorisedManagementWrites:
    def _person_change_payload(self, person, organization, new_type):
        return {
            "name": person.name,
            "email": person.email,
            "first_name": person.first_name,
            "last_name": person.last_name,
            "emailaddress_set-TOTAL_FORMS": "0",
            "emailaddress_set-INITIAL_FORMS": "0",
            "emailaddress_set-MIN_NUM_FORMS": "0",
            "emailaddress_set-MAX_NUM_FORMS": "1000",
            "affiliations-TOTAL_FORMS": "1",
            "affiliations-INITIAL_FORMS": "0",
            "affiliations-MIN_NUM_FORMS": "0",
            "affiliations-MAX_NUM_FORMS": "1000",
            "affiliations-0-organization": organization.pk,
            "affiliations-0-type": new_type,
            "identifiers-TOTAL_FORMS": "0",
            "identifiers-INITIAL_FORMS": "0",
            "identifiers-MIN_NUM_FORMS": "0",
            "identifiers-MAX_NUM_FORMS": "1000",
            "_continue": "Save and continue editing",
        }

    def _organization_change_payload(self, organization, candidate, new_type):
        return {
            "name": organization.name,
            "affiliations-TOTAL_FORMS": "1",
            "affiliations-INITIAL_FORMS": "0",
            "affiliations-MIN_NUM_FORMS": "0",
            "affiliations-MAX_NUM_FORMS": "1000",
            "affiliations-0-person": candidate.pk,
            "affiliations-0-type": new_type,
            "sub_organizations-TOTAL_FORMS": "0",
            "sub_organizations-INITIAL_FORMS": "0",
            "sub_organizations-MIN_NUM_FORMS": "0",
            "sub_organizations-MAX_NUM_FORMS": "1000",
            "_continue": "Save and continue editing",
        }

    def test_standalone_add_form_refuses_owner_without_manage_organization(
        self, client, person, organization
    ):
        from fairdm.factories import PersonFactory

        acting_user = PersonFactory(email="add-only-staff@example.com", is_staff=True)
        _grant(acting_user, Affiliation, "add_affiliation")
        _grant(acting_user, Organization, "view_organization")
        _grant(acting_user, Person, "view_person")
        client.force_login(acting_user)

        url = reverse("admin:contributors_affiliation_add")
        response = client.post(
            url,
            {
                "person": person.pk,
                "organization": organization.pk,
                "type": Affiliation.MembershipType.OWNER,
            },
        )

        assert response.status_code == 200
        assert "type" in response.context["adminform"].form.errors
        assert not Affiliation.objects.filter(
            person=person, organization=organization
        ).exists()
        assert not person.has_perm("contributors.manage_organization", organization)

    def test_standalone_add_form_allows_owner_with_manage_organization(
        self, client, organization
    ):
        from fairdm.factories import AffiliationFactory, PersonFactory

        manager = PersonFactory(
            email="org-manager@example.com", is_staff=True, is_active=True
        )
        AffiliationFactory(
            person=manager,
            organization=organization,
            type=Affiliation.MembershipType.OWNER,
        )
        _grant(manager, Affiliation, "add_affiliation")
        candidate = PersonFactory(email="candidate-owner@example.com")
        client.force_login(manager)

        url = reverse("admin:contributors_affiliation_add")
        response = client.post(
            url,
            {
                "person": candidate.pk,
                "organization": organization.pk,
                "type": Affiliation.MembershipType.OWNER,
            },
        )

        assert response.status_code == 302
        assert (
            Affiliation.objects.get(person=candidate, organization=organization).type
            == Affiliation.MembershipType.OWNER
        )

    def test_person_change_affiliation_inline_refuses_owner_without_manage_organization(
        self, client, person, organization
    ):
        person.is_staff = True
        person.save(update_fields=["is_staff"])
        _grant(person, Person, "change_person")
        _grant(person, Affiliation, "add_affiliation")
        client.force_login(person)

        url = reverse("admin:contributors_person_change", args=[person.pk])
        response = client.post(
            url,
            self._person_change_payload(
                person, organization, Affiliation.MembershipType.OWNER
            ),
        )

        assert response.status_code == 200
        assert not Affiliation.objects.filter(
            person=person, organization=organization
        ).exists()
        assert not person.has_perm("contributors.manage_organization", organization)

    def test_organization_change_member_inline_refuses_owner_without_manage_organization(
        self, client, organization
    ):
        from fairdm.factories import PersonFactory

        acting_user = PersonFactory(
            email="org-editor@example.com", is_staff=True, is_active=True
        )
        _grant(acting_user, Organization, "change_organization")
        _grant(acting_user, Affiliation, "add_affiliation")
        client.force_login(acting_user)
        candidate = PersonFactory(email="member-candidate@example.com")

        url = reverse("admin:contributors_organization_change", args=[organization.pk])
        response = client.post(
            url,
            self._organization_change_payload(
                organization, candidate, Affiliation.MembershipType.OWNER
            ),
        )

        assert response.status_code == 200
        assert not Affiliation.objects.filter(
            person=candidate, organization=organization
        ).exists()
        assert not candidate.has_perm("contributors.manage_organization", organization)


@pytest.mark.django_db
class TestAffiliationAdminObjectLevelChangeAndDelete:
    def test_change_permission_is_refused_for_a_staff_user_who_does_not_manage_the_organization(
        self, rf, affiliation
    ):
        from fairdm.contributors.admin import AffiliationAdmin
        from fairdm.factories import PersonFactory

        acting_user = PersonFactory(email="cannot-manage@example.com", is_staff=True)
        _grant(acting_user, Affiliation, "change_affiliation")

        request = rf.get("/")
        request.user = acting_user
        model_admin = AffiliationAdmin(Affiliation, admin.site)

        assert model_admin.has_change_permission(request, affiliation) is False

    def test_delete_permission_is_refused_for_a_staff_user_who_does_not_manage_the_organization(
        self, rf, affiliation
    ):
        from fairdm.contributors.admin import AffiliationAdmin
        from fairdm.factories import PersonFactory

        acting_user = PersonFactory(email="cannot-delete@example.com", is_staff=True)
        _grant(acting_user, Affiliation, "delete_affiliation")

        request = rf.get("/")
        request.user = acting_user
        model_admin = AffiliationAdmin(Affiliation, admin.site)

        assert model_admin.has_delete_permission(request, affiliation) is False

    def test_change_permission_is_granted_for_the_organizations_manager(
        self, rf, affiliation, organization
    ):
        from fairdm.contributors.admin import AffiliationAdmin
        from fairdm.factories import AffiliationFactory, PersonFactory

        manager = PersonFactory(email="manages-this-org-directly@example.com")
        AffiliationFactory(
            person=manager,
            organization=organization,
            type=Affiliation.MembershipType.OWNER,
        )
        _grant(manager, Affiliation, "change_affiliation")
        _grant(manager, Affiliation, "delete_affiliation")

        request = rf.get("/")
        request.user = manager
        model_admin = AffiliationAdmin(Affiliation, admin.site)

        assert model_admin.has_change_permission(request, affiliation) is True
        assert model_admin.has_delete_permission(request, affiliation) is True

    def test_change_view_is_allowed_for_the_organizations_manager(
        self, client, affiliation, organization
    ):
        from fairdm.factories import AffiliationFactory, PersonFactory

        manager = PersonFactory(email="manages-this-org@example.com", is_staff=True)
        AffiliationFactory(
            person=manager,
            organization=organization,
            type=Affiliation.MembershipType.OWNER,
        )
        _grant(manager, Affiliation, "change_affiliation")
        client.force_login(manager)

        url = reverse("admin:contributors_affiliation_change", args=[affiliation.pk])
        response = client.get(url)

        assert response.status_code == 200


@pytest.mark.django_db
class TestAffiliationAdminQuerysetScoping:
    def test_changelist_lists_only_managed_organizations_affiliations(self, client):
        from fairdm.factories import (
            AffiliationFactory,
            OrganizationFactory,
            PersonFactory,
        )

        manager = PersonFactory(email="scoped-manager@example.com", is_staff=True)
        managed_org = OrganizationFactory(name="Managed University")
        other_org = OrganizationFactory(name="Unmanaged University")

        AffiliationFactory(
            person=manager,
            organization=managed_org,
            type=Affiliation.MembershipType.OWNER,
        )
        visible_member = AffiliationFactory(
            organization=managed_org, type=Affiliation.MembershipType.MEMBER
        )
        hidden_member = AffiliationFactory(
            organization=other_org, type=Affiliation.MembershipType.MEMBER
        )

        _grant(manager, Affiliation, "view_affiliation")
        client.force_login(manager)

        url = reverse("admin:contributors_affiliation_changelist")
        response = client.get(url)

        assert response.status_code == 200
        content = response.content.decode()
        assert visible_member.person.name in content
        assert hidden_member.person.name not in content


@pytest.mark.django_db
class TestMergeViewRequiresPermission:
    def _staff_user(self, email):
        from fairdm.factories import PersonFactory

        return PersonFactory(email=email, is_staff=True, is_active=True)

    def test_merge_view_403s_for_non_superuser_staff(self, client, unclaimed_person):
        acting_user = self._staff_user("plain-staff-merge@example.com")
        client.force_login(acting_user)

        url = reverse("admin:contributors_person_merge", args=[unclaimed_person.pk])
        response = client.get(url)

        assert response.status_code == 403

    def test_merge_view_is_not_refused_for_a_superuser(
        self, admin_client, unclaimed_person
    ):
        url = reverse("admin:contributors_person_merge", args=[unclaimed_person.pk])
        response = admin_client.get(url)

        assert response.status_code == 200


@pytest.mark.django_db
class TestMergeViewAdmitsACommunityManager:
    def test_merge_view_proceeds_for_a_community_manager(
        self, client, unclaimed_person
    ):
        manager = _community_manager("merge-manager@example.com")
        client.force_login(manager)

        url = reverse("admin:contributors_person_merge", args=[unclaimed_person.pk])
        response = client.get(url)

        assert response.status_code == 200

    def test_a_person_holding_a_role_without_change_person_is_still_refused(
        self, client, unclaimed_person
    ):
        from django.contrib.auth.models import Group

        from fairdm.factories import PersonFactory
        from fairdm.portal_roles import PortalRoles

        PortalRoles.reconcile()
        curator = PersonFactory(email="curator-only@example.com", is_active=True)
        curator.groups.add(Group.objects.get(name=PortalRoles.DATA_CURATOR.name))
        client.force_login(curator)

        url = reverse("admin:contributors_person_merge", args=[unclaimed_person.pk])
        response = client.get(url)

        assert response.status_code == 403

    def test_the_actions_are_offered_to_a_community_manager_in_the_changelist(
        self, client
    ):
        manager = _community_manager("actions-manager@example.com")
        client.force_login(manager)

        url = reverse("admin:contributors_person_changelist")
        response = client.get(url)

        assert response.status_code == 200
        content = response.content.decode()
        assert "merge_person_action" in content
        assert "send_invitation_action" in content


@pytest.mark.django_db
class TestPersonAdminActionsHiddenFromNonSuperuser:
    def test_actions_are_absent_from_the_changelist_for_non_superuser_staff(
        self, client
    ):
        from fairdm.factories import PersonFactory

        acting_user = PersonFactory(
            email="no-actions-staff@example.com", is_staff=True, is_active=True
        )
        _grant(acting_user, Person, "view_person")
        client.force_login(acting_user)

        url = reverse("admin:contributors_person_changelist")
        response = client.get(url)

        assert response.status_code == 200
        content = response.content.decode()
        assert "merge_person_action" not in content
        assert "send_invitation_action" not in content

    def test_actions_are_present_in_the_changelist_for_a_superuser(self, admin_client):
        url = reverse("admin:contributors_person_changelist")
        response = admin_client.get(url)

        assert response.status_code == 200
        content = response.content.decode()
        assert "merge_person_action" in content
        assert "send_invitation_action" in content


def _community_manager(email="community-manager@example.com"):
    """Return a person holding the Community Manager role."""
    from django.contrib.auth.models import Group

    from fairdm.factories import PersonFactory
    from fairdm.portal_roles import PortalRoles

    PortalRoles.reconcile()
    manager = PersonFactory(email=email, is_active=True)
    manager.groups.add(Group.objects.get(name=PortalRoles.COMMUNITY_MANAGER.name))
    return manager


@pytest.mark.django_db
class TestPersonAdminFields:
    def test_a_community_manager_is_not_offered_the_account_escalation_fields(
        self, person
    ):
        model_admin = admin.site._registry[Person]
        request = RequestFactory().get("/")
        request.user = _community_manager()

        fieldsets = model_admin.get_fieldsets(request, person)
        form_class = model_admin.get_form(request, person)

        field_names = _fieldset_field_names(fieldsets)
        # `groups` grants the same rights by proxy, so it needs narrowing as well.
        assert not {"is_superuser", "is_staff", "password", "groups"} & field_names
        assert not {"is_superuser", "is_staff", "password", "groups"} & set(
            form_class.base_fields
        )

    def test_a_superuser_is_still_offered_all_three(self, person, superuser):
        model_admin = admin.site._registry[Person]
        request = RequestFactory().get("/")
        request.user = superuser

        fieldsets = model_admin.get_fieldsets(request, person)
        form_class = model_admin.get_form(request, person)

        field_names = _fieldset_field_names(fieldsets)
        assert {"is_superuser", "is_staff", "password", "groups"} <= field_names
        assert {"is_superuser", "is_staff", "groups"} <= set(form_class.base_fields)

    def test_posting_is_superuser_on_leaves_the_flag_unchanged_for_the_actor(self):
        model_admin = admin.site._registry[Person]
        manager = _community_manager()
        request = RequestFactory().get("/")
        request.user = manager

        form_class = model_admin.get_form(request, manager)
        form = form_class(
            data={
                "first_name": manager.first_name,
                "last_name": manager.last_name,
                "name": manager.name,
                "email": manager.email,
                "is_active": "on",
                "is_superuser": "on",
                "groups": [str(g.pk) for g in manager.groups.all()],
            },
            instance=manager,
        )

        assert form.is_valid(), form.errors
        saved = form.save()

        assert saved.is_superuser is False

    def test_posting_is_superuser_on_leaves_the_flag_unchanged_for_somebody_else(
        self, person
    ):
        model_admin = admin.site._registry[Person]
        manager = _community_manager()
        request = RequestFactory().get("/")
        request.user = manager

        form_class = model_admin.get_form(request, person)
        form = form_class(
            data={
                "first_name": person.first_name,
                "last_name": person.last_name,
                "name": person.name,
                "email": person.email,
                "is_active": "on",
                "is_superuser": "on",
            },
            instance=person,
        )

        assert form.is_valid(), form.errors
        saved = form.save()

        assert saved.is_superuser is False

    def test_posting_a_data_curator_group_id_leaves_membership_unchanged(self):
        from django.contrib.auth.models import Group

        from fairdm.portal_roles import PortalRoles

        model_admin = admin.site._registry[Person]
        manager = _community_manager()
        original_group_ids = set(manager.groups.values_list("pk", flat=True))
        data_curator = Group.objects.get(name=PortalRoles.DATA_CURATOR.name)

        request = RequestFactory().get("/")
        request.user = manager

        form_class = model_admin.get_form(request, manager)
        form = form_class(
            data={
                "first_name": manager.first_name,
                "last_name": manager.last_name,
                "name": manager.name,
                "email": manager.email,
                "is_active": "on",
                "groups": [str(data_curator.pk)],
            },
            instance=manager,
        )

        assert form.is_valid(), form.errors
        saved = form.save()

        assert set(saved.groups.values_list("pk", flat=True)) == original_group_ids

    def test_a_portal_administrator_can_still_see_and_set_groups(self):
        from django.contrib.auth.models import Group

        from fairdm.factories import PersonFactory
        from fairdm.portal_roles import PortalRoles

        PortalRoles.reconcile()
        portal_admin = PersonFactory(email="portal-admin@example.com", is_active=True)
        portal_admin.groups.add(
            Group.objects.get(name=PortalRoles.PORTAL_ADMINISTRATOR.name)
        )
        data_curator = Group.objects.get(name=PortalRoles.DATA_CURATOR.name)

        model_admin = admin.site._registry[Person]
        request = RequestFactory().get("/")
        request.user = portal_admin

        fieldsets = model_admin.get_fieldsets(request, portal_admin)
        assert "groups" in _fieldset_field_names(fieldsets)

        form_class = model_admin.get_form(request, portal_admin)
        assert "groups" in form_class.base_fields

        form = form_class(
            data={
                "first_name": portal_admin.first_name,
                "last_name": portal_admin.last_name,
                "name": portal_admin.name,
                "email": portal_admin.email,
                "is_active": "on",
                "groups": [str(g.pk) for g in portal_admin.groups.all()]
                + [str(data_curator.pk)],
            },
            instance=portal_admin,
        )

        assert form.is_valid(), form.errors
        saved = form.save()

        assert data_curator in saved.groups.all()


class TestClaimingAuditLogAdminView:
    def test_admin_has_no_change_permission(self, db, admin_client, audit_log_entry):
        from django.urls import reverse

        url = reverse(
            "admin:contributors_claimingauditlog_change", args=[audit_log_entry.pk]
        )
        response = admin_client.get(url)
        assert response.status_code == 403


def _fieldset_field_names(fieldsets):
    """Flatten a ModelAdmin fieldsets structure into a flat set of field names."""
    names = set()
    for _, opts in fieldsets:
        for field in opts["fields"]:
            if isinstance(field, (list, tuple)):
                names.update(field)
            else:
                names.add(field)
    return names


@pytest.mark.django_db
class TestPersonAdmin:
    def test_list_display_reports_account_state(self, person, unclaimed_person):
        model_admin = admin.site._registry[Person]
        assert "account_state" in model_admin.list_display
        assert str(model_admin.account_state(person)) == "Claimed"
        assert str(model_admin.account_state(unclaimed_person)) == "Ghost"


@pytest.mark.django_db
class TestContributorAdminSmoke:
    #: The status each registered model's changelist, add page and change page answer
    #: with.
    EXPECTED = {
        "person": (200, 200, 200),
        "organization": (200, 200, 200),
        "affiliation": (200, 200, 200),
        "claimingauditlog": (200, 403, 403),
        "withheldprofile": (200, 403, 200),
    }

    def test_every_registered_page_answers_as_expected(
        self, admin_client, person, organization, affiliation, audit_log_entry
    ):
        from django.apps import apps

        instances = {
            "person": person,
            "organization": organization,
            "affiliation": affiliation,
            "claimingauditlog": audit_log_entry,
            "withheldprofile": WithheldProfile.objects.create(person=PersonFactory()),
        }
        app_models = set(apps.get_app_config("contributors").get_models())
        registered = [model for model in admin.site._registry if model in app_models]

        failures = []
        if {model._meta.model_name for model in registered} != set(self.EXPECTED):
            failures.append(
                f"registered models {sorted(m._meta.model_name for m in registered)}"
                f" differ from {sorted(self.EXPECTED)}"
            )
        for model in registered:
            opts = model._meta
            expected = self.EXPECTED.get(opts.model_name)
            if expected is None:
                continue
            obj = instances[opts.model_name]
            pages = {
                "changelist": ("changelist", [], expected[0]),
                "add": ("add", [], expected[1]),
                "change": ("change", [obj.pk], expected[2]),
            }
            for label, (view, args, status) in pages.items():
                url = reverse(
                    f"admin:{opts.app_label}_{opts.model_name}_{view}", args=args
                )
                got = admin_client.get(url).status_code
                if got != status:
                    failures.append(
                        f"{model.__name__} {label}: {got}, expected {status}"
                    )
        assert not failures, failures


def _admitted_holder_of(role, email):
    """Return a person holding a shipped role, which admits them to the administration."""
    from django.contrib.auth.models import Group

    from fairdm.factories import PersonFactory
    from fairdm.portal_roles import PortalRoles

    PortalRoles.reconcile()
    holder = PersonFactory(email=email, is_active=True)
    holder.groups.add(Group.objects.get(name=role.name))
    return holder


@pytest.mark.django_db
class TestPersonImportAndExportPermissions:
    def test_a_role_without_the_permission_to_add_people_cannot_open_the_import(
        self, client
    ):
        from fairdm.portal_roles import PortalRoles

        for role in (
            PortalRoles.PORTAL_ADMINISTRATOR,
            PortalRoles.DATA_CURATOR,
            PortalRoles.COMMUNITY_MANAGER,
        ):
            client.force_login(_admitted_holder_of(role, f"{role.name}@example.com"))

            response = client.get(reverse("admin:contributors_person_import"))

            assert response.status_code == 403, role.name

    def test_a_role_without_the_permission_to_add_people_cannot_run_an_import(
        self, client
    ):
        from fairdm.portal_roles import PortalRoles

        manager = _admitted_holder_of(
            PortalRoles.COMMUNITY_MANAGER, "import-manager@example.com"
        )
        client.force_login(manager)

        response = client.post(reverse("admin:contributors_person_process_import"))

        assert response.status_code == 403

    def test_the_import_button_is_withheld_from_someone_who_cannot_add_people(
        self, client
    ):
        from fairdm.portal_roles import PortalRoles

        manager = _admitted_holder_of(
            PortalRoles.COMMUNITY_MANAGER, "button-manager@example.com"
        )
        client.force_login(manager)

        response = client.get(reverse("admin:contributors_person_changelist"))

        assert response.status_code == 200
        assert response.context["has_import_permission"] is False
        assert response.context["has_export_permission"] is True

    def test_someone_granted_the_permission_to_add_people_can_open_the_import(
        self, client
    ):
        from fairdm.factories import PersonFactory

        staff = PersonFactory(
            email="adds-people@example.com", is_staff=True, is_active=True
        )
        _grant(staff, Person, "add_person")
        client.force_login(staff)

        response = client.get(reverse("admin:contributors_person_import"))

        assert response.status_code == 200

    def test_a_role_that_can_view_people_can_export_them(self, client):
        from fairdm.portal_roles import PortalRoles

        for role in (PortalRoles.PORTAL_ADMINISTRATOR, PortalRoles.COMMUNITY_MANAGER):
            client.force_login(
                _admitted_holder_of(role, f"export-{role.name}@example.com")
            )

            response = client.get(reverse("admin:contributors_person_export"))

            assert response.status_code == 200, role.name

    def test_a_role_that_cannot_view_people_cannot_export_them(self, client):
        from fairdm.portal_roles import PortalRoles

        curator = _admitted_holder_of(
            PortalRoles.DATA_CURATOR, "export-curator@example.com"
        )
        client.force_login(curator)

        response = client.get(reverse("admin:contributors_person_export"))

        assert response.status_code == 403


@pytest.mark.django_db
class TestPossibleDuplicatesPanel:
    def test_the_match_is_shown_as_the_verdict_of_the_name_rule(self, admin_client):
        from fairdm.factories import PersonFactory

        person = PersonFactory(name="Margaret Hamilton")
        PersonFactory(name="Margaret Hamiltom")

        response = admin_client.get(
            reverse("admin:contributors_person_change", args=[person.pk])
        )

        assert "<td>Exact match</td>" in response.content.decode()


@pytest.mark.django_db
class TestMergePagePreselection:
    def _merge_url(self, person, merge_into):
        url = reverse("admin:contributors_person_merge", args=[person.pk])
        return f"{url}?merge_into={merge_into}"

    def test_the_person_named_in_the_query_is_chosen(
        self, admin_client, unclaimed_person
    ):
        from fairdm.factories import PersonFactory

        target = PersonFactory()

        response = admin_client.get(self._merge_url(unclaimed_person, target.uuid))

        assert response.context["form"]["merge_into"].value() == target.uuid

    def test_the_merge_page_carries_the_scripts_of_the_target_field(
        self, admin_client, unclaimed_person
    ):
        response = admin_client.get(
            reverse("admin:contributors_person_merge", args=[unclaimed_person.pk])
        )

        media = str(response.context["form"].media)
        assert media
        assert media in response.content.decode()

    def test_the_chosen_person_is_drawn_in_the_field(
        self, admin_client, unclaimed_person
    ):
        from fairdm.factories import PersonFactory

        target = PersonFactory(name="Margaret Hamilton")

        response = admin_client.get(self._merge_url(unclaimed_person, target.uuid))

        assert target.name in response.content.decode()

    def test_a_query_that_cannot_name_a_choice_chooses_nothing(
        self, admin_client, unclaimed_person, admin_user
    ):
        for merge_into in (
            "not-a-number",
            "99999999",
            "",
            unclaimed_person.uuid,
            admin_user.uuid,
        ):
            response = admin_client.get(self._merge_url(unclaimed_person, merge_into))

            assert response.status_code == 200, merge_into
            assert response.context["form"]["merge_into"].value() is None, merge_into


@pytest.mark.django_db
class TestSendInvitationAction:
    def test_it_emails_each_selected_unclaimed_person_and_reports_the_count(
        self, admin_client
    ):
        from django.core import mail

        from fairdm.contrib.onboarding.models import Invitation

        profile = Person.objects.create_unclaimed(
            first_name="Lena", last_name="Hoffmann"
        )
        Person.objects.filter(pk=profile.pk).update(email="lena@example.com")

        response = admin_client.post(
            reverse("admin:contributors_person_changelist"),
            {"action": "send_invitation_action", "_selected_action": [profile.pk]},
            follow=True,
        )

        assert mail.outbox[-1].to == ["lena@example.com"]
        assert Invitation.objects.filter(profile=profile).count() == 1
        messages = [str(m) for m in get_messages(response.wsgi_request)]
        assert "1 invitation was sent." in messages


def role_holder(role_name, email):
    """Return an active, claimed person holding the named portal role."""
    from django.contrib.auth.models import Group

    from fairdm.portal_roles import PortalRoles

    PortalRoles.reconcile()
    holder = PersonFactory(email=email, is_active=True, is_claimed=True, password="x")
    holder.groups.add(Group.objects.get(name=role_name))
    return holder


PEOPLE_CARE_ROLES = ["Community Manager", "Portal Administrator"]


def account_of_kind(kind):
    """Return a person someone can sign in to, of the given kind."""
    from allauth.socialaccount.models import SocialAccount
    from django.utils import timezone

    if kind == "superuser":
        # As `createsuperuser` makes one: never marked claimed, never signed in.
        return PersonFactory(
            email="root@example.org", is_superuser=True, is_staff=True, password="x"
        )
    if kind == "claimed":
        return PersonFactory(email="claimed@example.org", is_claimed=True, password="x")
    if kind == "role holder":
        return role_holder("Data Curator", "curator@example.org")
    if kind == "signed in once":
        person = PersonFactory(email="signed-in@example.org")
        Person.objects.filter(pk=person.pk).update(last_login=timezone.now())
        person.refresh_from_db()
        return person
    if kind == "deactivated":
        return PersonFactory(
            email="deactivated@example.org",
            is_claimed=True,
            is_active=False,
            password="x",
        )
    if kind == "orcid only":
        person = PersonFactory(email="orcid-only@example.org")
        SocialAccount.objects.create(user=person, provider="orcid", uid="0000-0001")
        return person
    raise ValueError(kind)


PROTECTED_KINDS = ["superuser", "role holder"]
ORDINARY_ACCOUNT_KINDS = ["claimed", "signed in once", "deactivated", "orcid only"]


def unchanged_change_form_data(page):
    """Return the POST data that saves a person's change page as it was rendered."""
    form = page.context["adminform"].form
    data = {}
    for name, field in form.fields.items():
        value = form.initial.get(name, field.initial)
        if value is None:
            continue
        if isinstance(value, (list, tuple)):
            data[name] = [getattr(item, "pk", item) for item in value]
        elif hasattr(value, "pk"):
            data[name] = value.pk
        elif isinstance(value, bool):
            if value:
                data[name] = "on"
        else:
            data[name] = value
    data.pop("image", None)
    for inline in page.context["inline_admin_formsets"]:
        management = inline.formset.management_form
        prefix = management.prefix
        data[f"{prefix}-TOTAL_FORMS"] = 0
        data[f"{prefix}-INITIAL_FORMS"] = 0
        data[f"{prefix}-MIN_NUM_FORMS"] = 0
        data[f"{prefix}-MAX_NUM_FORMS"] = 1000
    return data


@pytest.mark.django_db
class TestPeopleCareRolesChangeTheEmailOfAnOrdinaryAccountOnly:
    @pytest.mark.parametrize("role", PEOPLE_CARE_ROLES)
    @pytest.mark.parametrize("kind", PROTECTED_KINDS)
    def test_the_change_page_offers_no_email_field(self, client, role, kind):
        client.force_login(role_holder(role, "people-care@example.com"))
        account = account_of_kind(kind)

        page = client.get(
            reverse("admin:contributors_person_change", args=[account.pk])
        )

        assert page.status_code == 200
        assert "email" not in page.context["adminform"].form.fields

    @pytest.mark.parametrize("role", PEOPLE_CARE_ROLES)
    @pytest.mark.parametrize("kind", PROTECTED_KINDS)
    def test_posting_a_new_email_leaves_the_account_unchanged(self, client, role, kind):
        client.force_login(role_holder(role, "people-care@example.com"))
        account = account_of_kind(kind)
        url = reverse("admin:contributors_person_change", args=[account.pk])
        data = unchanged_change_form_data(client.get(url))
        data["email"] = "elsewhere@example.net"

        client.post(url, data)

        account.refresh_from_db()
        assert account.email != "elsewhere@example.net"

    def test_a_password_reset_never_reaches_an_address_the_role_posted(self, client):
        from django.core import mail

        client.force_login(role_holder("Community Manager", "people-care@example.com"))
        root = account_of_kind("superuser")
        url = reverse("admin:contributors_person_change", args=[root.pk])
        data = unchanged_change_form_data(client.get(url))
        data["email"] = "elsewhere@example.net"
        client.post(url, data)
        client.logout()
        mail.outbox.clear()

        client.post(
            reverse("account_reset_password"), {"email": "elsewhere@example.net"}
        )

        # allauth may say the address has no account, but never sends a reset link.
        to_the_address = [m for m in mail.outbox if "elsewhere@example.net" in m.to]
        assert not [m for m in to_the_address if "/reset/key/" in m.body]

    @pytest.mark.parametrize("role", PEOPLE_CARE_ROLES)
    def test_the_email_of_a_profile_nobody_can_sign_in_to_stays_editable(
        self, client, role
    ):
        client.force_login(role_holder(role, "people-care@example.com"))
        profile = Person.objects.create_unclaimed(
            first_name="Lena", last_name="Hoffmann"
        )
        url = reverse("admin:contributors_person_change", args=[profile.pk])
        data = unchanged_change_form_data(client.get(url))
        data["email"] = "lena@example.com"

        response = client.post(url, data)

        assert response.status_code == 302
        profile.refresh_from_db()
        assert profile.email == "lena@example.com"

    def test_a_superuser_may_change_the_email_of_any_account(self, admin_client):
        account = account_of_kind("claimed")
        url = reverse("admin:contributors_person_change", args=[account.pk])
        data = unchanged_change_form_data(admin_client.get(url))
        data["email"] = "new-address@example.org"

        response = admin_client.post(url, data)

        assert response.status_code == 302
        account.refresh_from_db()
        assert account.email == "new-address@example.org"


@pytest.mark.django_db
class TestPeopleCareRolesMergeAwayAnOrdinaryAccountOnly:
    # The Portal Administrator cannot open the merge page at all
    # (TestOnlyTheCommunityManagerMergesAndInvites).
    @pytest.mark.parametrize("kind", PROTECTED_KINDS)
    def test_the_merge_page_refuses_to_discard_an_account(self, client, kind):
        holder = role_holder("Community Manager", "people-care@example.com")
        account = account_of_kind(kind)
        client.force_login(holder)

        response = client.post(
            reverse("admin:contributors_person_merge", args=[account.pk]),
            {"merge_into": holder.uuid},
        )

        assert Person.objects.filter(pk=account.pk).exists()
        assert response.status_code == 302
        assert response.url == reverse(
            "admin:contributors_person_change", args=[account.pk]
        )
        levels = [m.level_tag for m in get_messages(response.wsgi_request)]
        assert "error" in levels

    def test_opening_the_merge_page_for_a_superuser_is_refused_too(self, client):
        client.force_login(role_holder("Community Manager", "people-care@example.com"))
        account = account_of_kind("superuser")

        response = client.get(
            reverse("admin:contributors_person_merge", args=[account.pk])
        )

        assert response.status_code == 302

    def test_a_community_manager_still_merges_a_profile_nobody_can_sign_in_to(
        self, client
    ):
        holder = role_holder("Community Manager", "people-care@example.com")
        profile = Person.objects.create_unclaimed(
            first_name="Lena", last_name="Hoffmann"
        )
        keep = Person.objects.create_unclaimed(first_name="Lena", last_name="Hoffmann")
        client.force_login(holder)

        response = client.post(
            reverse("admin:contributors_person_merge", args=[profile.pk]),
            {"merge_into": keep.uuid},
        )

        assert response.status_code == 302
        assert not Person.objects.filter(pk=profile.pk).exists()

    def test_a_superuser_may_merge_away_an_account(self, admin_client):
        account = account_of_kind("claimed")
        keep = PersonFactory(email="keep@example.org", is_claimed=True, password="x")

        response = admin_client.post(
            reverse("admin:contributors_person_merge", args=[account.pk]),
            {"merge_into": keep.uuid},
        )

        assert response.status_code == 302
        assert not Person.objects.filter(pk=account.pk).exists()


@pytest.mark.django_db
class TestCommunityManagerAccountCareOnOrdinaryAccounts:
    @pytest.mark.parametrize("role", PEOPLE_CARE_ROLES)
    @pytest.mark.parametrize("kind", ORDINARY_ACCOUNT_KINDS)
    def test_the_email_of_an_ordinary_account_is_changed_and_recorded(
        self, client, role, kind
    ):
        from actstream.models import Action

        from fairdm.contributors.signals import AccountCare

        holder = role_holder(role, "people-care@example.com")
        client.force_login(holder)
        account = account_of_kind(kind)
        url = reverse("admin:contributors_person_change", args=[account.pk])
        data = unchanged_change_form_data(client.get(url))
        data["email"] = "elsewhere@example.net"

        response = client.post(url, data)

        assert response.status_code == 302
        account.refresh_from_db()
        assert account.email == "elsewhere@example.net"
        recorded = Action.objects.get(verb=AccountCare.EMAIL_CHANGED)
        assert recorded.actor == holder
        assert recorded.target == account
        assert recorded.description == ""

    @pytest.mark.parametrize("role", PEOPLE_CARE_ROLES)
    def test_an_ordinary_account_is_deactivated_and_recorded(self, client, role):
        from actstream.models import Action

        from fairdm.contributors.signals import AccountCare

        holder = role_holder(role, "people-care@example.com")
        client.force_login(holder)
        account = account_of_kind("claimed")
        url = reverse("admin:contributors_person_change", args=[account.pk])
        data = unchanged_change_form_data(client.get(url))
        data.pop("is_active")

        response = client.post(url, data)

        assert response.status_code == 302
        account.refresh_from_db()
        assert account.is_active is False
        recorded = Action.objects.get(verb=AccountCare.DEACTIVATED)
        assert (recorded.actor, recorded.target) == (holder, account)

    @pytest.mark.parametrize("role", PEOPLE_CARE_ROLES)
    def test_a_superuser_cannot_be_changed_at_all(self, client, role):
        client.force_login(role_holder(role, "people-care@example.com"))
        account = account_of_kind("superuser")
        url = reverse("admin:contributors_person_change", args=[account.pk])
        data = unchanged_change_form_data(client.get(url))
        data.pop("is_active", None)
        data["first_name"] = "Changed"

        response = client.post(url, data)

        assert response.status_code == 403
        account.refresh_from_db()
        assert account.is_active is True
        assert account.first_name != "Changed"

    def test_a_community_manager_cannot_change_another_role_holder(self, client):
        client.force_login(role_holder("Community Manager", "people-care@example.com"))
        account = account_of_kind("role holder")
        url = reverse("admin:contributors_person_change", args=[account.pk])
        data = unchanged_change_form_data(client.get(url))
        data.pop("is_active", None)
        data["first_name"] = "Changed"

        response = client.post(url, data)

        assert response.status_code == 403
        account.refresh_from_db()
        assert account.is_active is True
        assert account.first_name != "Changed"

    def test_a_portal_administrator_changes_only_the_roles_of_a_role_holder(
        self, client
    ):
        from django.contrib.auth.models import Group

        client.force_login(
            role_holder("Portal Administrator", "portal-admin@example.com")
        )
        account = account_of_kind("role holder")
        url = reverse("admin:contributors_person_change", args=[account.pk])
        data = unchanged_change_form_data(client.get(url))
        data.pop("is_active", None)
        data["first_name"] = "Changed"
        data["email"] = "elsewhere@example.net"
        manager = Group.objects.get(name="Community Manager")
        data["groups"] = [*data["groups"], manager.pk]

        response = client.post(url, data)

        assert response.status_code == 302
        account.refresh_from_db()
        assert account.is_active is True
        assert account.first_name != "Changed"
        assert account.email == "curator@example.org"
        assert manager in account.groups.all()

    def test_a_portal_administrator_takes_a_role_from_a_role_holder(self, client):
        client.force_login(
            role_holder("Portal Administrator", "portal-admin@example.com")
        )
        account = account_of_kind("role holder")
        url = reverse("admin:contributors_person_change", args=[account.pk])
        data = unchanged_change_form_data(client.get(url))
        data["groups"] = []

        response = client.post(url, data)

        assert response.status_code == 302
        assert not account.groups.exists()

    def test_a_portal_administrator_cannot_change_their_own_roles(self, client):
        from django.contrib.auth.models import Group

        holder = role_holder("Portal Administrator", "portal-admin@example.com")
        client.force_login(holder)
        url = reverse("admin:contributors_person_change", args=[holder.pk])
        manager = Group.objects.get(name="Community Manager")

        response = client.post(
            url, {"groups": [*holder.groups.values_list("pk", flat=True), manager.pk]}
        )

        assert response.status_code == 403
        assert manager not in holder.groups.all()

    @pytest.mark.parametrize("role", PEOPLE_CARE_ROLES)
    def test_a_role_holder_cannot_change_their_own_account(self, client, role):
        holder = role_holder(role, "people-care@example.com")
        client.force_login(holder)
        url = reverse("admin:contributors_person_change", args=[holder.pk])

        assert client.get(url).status_code == 200
        assert client.post(url, {"first_name": "Changed"}).status_code == 403

    def test_a_superuser_may_change_a_role_holder(self, admin_client):
        holder = role_holder("Community Manager", "people-care@example.com")
        url = reverse("admin:contributors_person_change", args=[holder.pk])
        data = unchanged_change_form_data(admin_client.get(url))
        data["first_name"] = "Changed"

        response = admin_client.post(url, data)

        assert response.status_code == 302
        holder.refresh_from_db()
        assert holder.first_name == "Changed"

    def test_the_merge_of_an_ordinary_account_is_offered_and_done(self, client):
        holder = role_holder("Community Manager", "people-care@example.com")
        client.force_login(holder)
        account = account_of_kind("claimed")
        keep = PersonFactory(email="keep@example.org", is_claimed=True, password="x")

        response = client.post(
            reverse("admin:contributors_person_merge", args=[account.pk]),
            {"merge_into": keep.uuid},
        )

        assert response.status_code == 302
        assert not Person.objects.filter(pk=account.pk).exists()

    def test_the_merge_page_lists_the_claims_and_invitations_that_move(self, client):
        from fairdm.contrib.onboarding.models import Invitation, ProfileClaim

        client.force_login(role_holder("Community Manager", "people-care@example.com"))
        profile = Person.objects.create_unclaimed(first_name="Lena", last_name="H")
        Invitation.objects.create(profile=profile, email="lena@example.com")
        ProfileClaim.objects.create(
            claimant=PersonFactory(),
            profile=profile,
            profile_name="Lena H",
            evidence="name",
        )

        page = client.get(reverse("admin:contributors_person_merge", args=[profile.pk]))

        assert page.context["moving"] == {"claims": 1, "invitations": 1}

    def test_the_merge_page_counts_a_decided_claim_the_merge_moves(self, client):
        from fairdm.contrib.onboarding.models import ProfileClaim

        client.force_login(role_holder("Community Manager", "people-care@example.com"))
        profile = Person.objects.create_unclaimed(first_name="Lena", last_name="H")
        ProfileClaim.objects.create(
            claimant=PersonFactory(),
            profile=profile,
            profile_name="Lena H",
            evidence="name",
            status=ProfileClaim.Status.DECLINED,
        )

        page = client.get(reverse("admin:contributors_person_merge", args=[profile.pk]))

        assert page.context["moving"] == {"claims": 1, "invitations": 0}


@pytest.mark.django_db
class TestOnlyTheCommunityManagerMergesAndInvites:
    """Merging and inviting need the Community Manager role, or a superuser."""

    @staticmethod
    def offered_actions(client, person):
        client.force_login(person)
        page = client.get(reverse("admin:contributors_person_changelist"))
        content = page.content.decode()
        return {
            action
            for action in ("merge_person_action", "send_invitation_action")
            if action in content
        }

    def test_a_portal_administrator_is_offered_neither_action(self, client):
        holder = role_holder("Portal Administrator", "portal-admin@example.com")

        assert self.offered_actions(client, holder) == set()

    def test_a_portal_administrator_is_refused_the_merge_page(self, client):
        holder = role_holder("Portal Administrator", "portal-admin@example.com")
        profile = Person.objects.create_unclaimed(first_name="Ana", last_name="Silva")
        client.force_login(holder)

        response = client.get(
            reverse("admin:contributors_person_merge", args=[profile.pk])
        )

        assert response.status_code == 403

    def test_staff_holding_change_person_directly_is_refused_the_merge_page(
        self, client
    ):
        staff = PersonFactory(email="staff@example.com", is_staff=True, is_active=True)
        _grant(staff, Person, "view_person")
        _grant(staff, Person, "change_person")
        profile = Person.objects.create_unclaimed(first_name="Ana", last_name="Silva")
        client.force_login(staff)

        response = client.get(
            reverse("admin:contributors_person_merge", args=[profile.pk])
        )

        assert response.status_code == 403

    def test_a_portal_administrator_who_is_also_community_manager_is_offered_both(
        self, client
    ):
        from django.contrib.auth.models import Group

        holder = role_holder("Portal Administrator", "portal-admin@example.com")
        holder.groups.add(Group.objects.get(name="Community Manager"))

        assert self.offered_actions(client, holder) == {
            "merge_person_action",
            "send_invitation_action",
        }


@pytest.mark.django_db
class TestPortalAdministratorAssignsOnlyPortalRoles:
    """A Portal Administrator gives people the four portal roles and no other group."""

    @pytest.fixture
    def portal_admin(self):
        return role_holder("Portal Administrator", "portal-admin@example.com")

    @pytest.fixture
    def portal_made_group(self):
        from django.contrib.auth.models import Group

        return Group.objects.create(name="Can change permissions")

    def test_the_groups_offered_are_the_four_roles(
        self, portal_admin, portal_made_group
    ):
        from fairdm.portal_roles import PortalRoles

        request = RequestFactory().get("/")
        request.user = portal_admin
        form_class = admin.site._registry[Person].get_form(request, portal_admin)

        offered = set(
            form_class.base_fields["groups"].queryset.values_list("name", flat=True)
        )

        assert offered == set(PortalRoles.shipped_names())

    def test_posting_another_group_is_refused(
        self, client, portal_admin, portal_made_group
    ):
        person = PersonFactory(email="someone@example.com", is_active=True)
        url = reverse("admin:contributors_person_change", args=[person.pk])
        client.force_login(portal_admin)
        data = unchanged_change_form_data(client.get(url))
        data["groups"] = [portal_made_group.pk]

        client.post(url, data)

        assert portal_made_group not in person.groups.all()

    def test_saving_a_person_keeps_groups_outside_the_roles(
        self, client, portal_admin, portal_made_group
    ):
        from django.contrib.auth.models import Group

        person = PersonFactory(email="someone@example.com", is_active=True)
        person.groups.add(portal_made_group)
        curator = Group.objects.get(name="Data Curator")
        url = reverse("admin:contributors_person_change", args=[person.pk])
        client.force_login(portal_admin)
        data = unchanged_change_form_data(client.get(url))
        # The selector shows only the groups it offers, so only those are sent back.
        data["groups"] = [curator.pk]

        response = client.post(url, data)

        assert response.status_code == 302
        assert set(person.groups.all()) == {portal_made_group, curator}

    def test_the_group_search_offers_only_the_roles(
        self, client, portal_admin, portal_made_group
    ):
        from fairdm.portal_roles import PortalRoles

        client.force_login(portal_admin)

        response = client.get(
            reverse("admin:autocomplete"),
            {
                "app_label": "contributors",
                "model_name": "person",
                "field_name": "groups",
                "term": "",
            },
        )

        names = {item["text"] for item in response.json()["results"]}
        assert names == set(PortalRoles.shipped_names())

    def test_a_superuser_is_offered_every_group(self, superuser, portal_made_group):
        from django.contrib.auth.models import Group

        request = RequestFactory().get("/")
        request.user = superuser
        form_class = admin.site._registry[Person].get_form(request, superuser)

        assert set(form_class.base_fields["groups"].queryset) == set(
            Group.objects.all()
        )


@pytest.mark.django_db
class TestPasswordRouteIsForSuperusersOnly:
    @pytest.mark.parametrize("role", PEOPLE_CARE_ROLES)
    def test_a_role_holder_cannot_set_a_members_password(self, client, role):
        client.force_login(role_holder(role, "people-care@example.com"))
        member = account_of_kind("claimed")
        url = reverse("admin:auth_user_password_change", args=[member.pk])

        assert client.get(url).status_code == 403
        response = client.post(
            url, {"password1": "a-new-Passw0rd-xyz", "password2": "a-new-Passw0rd-xyz"}
        )

        assert response.status_code == 403
        member.refresh_from_db()
        assert not member.check_password("a-new-Passw0rd-xyz")

    def test_a_superuser_sets_a_members_password(self, admin_client):
        member = account_of_kind("claimed")
        url = reverse("admin:auth_user_password_change", args=[member.pk])

        response = admin_client.post(
            url, {"password1": "a-new-Passw0rd-xyz", "password2": "a-new-Passw0rd-xyz"}
        )

        assert response.status_code == 302
        member.refresh_from_db()
        assert member.check_password("a-new-Passw0rd-xyz")


FAILING_RECORD = "fairdm.contrib.activity.receivers.action.send"


@pytest.mark.django_db
class TestAccountCareFailsClosed:
    @pytest.mark.parametrize("role", PEOPLE_CARE_ROLES)
    def test_a_change_that_cannot_be_recorded_is_not_made(self, client, role):
        from unittest import mock

        holder = role_holder(role, "people-care@example.com")
        client.force_login(holder)
        account = account_of_kind("claimed")
        url = reverse("admin:contributors_person_change", args=[account.pk])
        data = unchanged_change_form_data(client.get(url))
        data["email"] = "elsewhere@example.net"
        data.pop("is_active")

        with mock.patch(FAILING_RECORD, side_effect=RuntimeError("down")):
            response = client.post(url, data, follow=True)

        assert response.status_code == 200
        account.refresh_from_db()
        assert account.email == "claimed@example.org"
        assert account.is_active is True
        messages = [str(m) for m in get_messages(response.wsgi_request)]
        assert any("could not be recorded" in m for m in messages)

    def test_an_address_change_in_the_inline_is_recorded_naming_who_and_on_whom(
        self, admin_client
    ):
        from actstream.models import Action
        from allauth.account.models import EmailAddress

        from fairdm.contributors.signals import AccountCare

        account = account_of_kind("claimed")
        address = EmailAddress.objects.create(
            user=account, email=account.email, primary=True, verified=True
        )
        url = reverse("admin:contributors_person_change", args=[account.pk])
        data = unchanged_change_form_data(admin_client.get(url))
        data.update(
            {
                "emailaddress_set-TOTAL_FORMS": 1,
                "emailaddress_set-INITIAL_FORMS": 1,
                "emailaddress_set-0-id": address.pk,
                "emailaddress_set-0-user": account.pk,
                "emailaddress_set-0-email": "second@example.net",
                "emailaddress_set-0-primary": "on",
                "emailaddress_set-0-verified": "on",
            }
        )

        response = admin_client.post(url, data)

        assert response.status_code == 302
        recorded = Action.objects.get(verb=AccountCare.EMAIL_CHANGED)
        assert recorded.target == account
        assert recorded.description == ""

    def test_account_care_works_where_nothing_listens_for_it(self, client):
        from actstream.models import Action

        from fairdm.contrib.activity import receivers
        from fairdm.contributors.signals import account_care_done

        client.force_login(role_holder("Community Manager", "people-care@example.com"))
        account = account_of_kind("claimed")
        url = reverse("admin:contributors_person_change", args=[account.pk])
        data = unchanged_change_form_data(client.get(url))
        data["email"] = "elsewhere@example.net"
        uid = "activity.record_account_care"
        account_care_done.disconnect(dispatch_uid=uid)
        try:
            response = client.post(url, data)
        finally:
            account_care_done.connect(receivers.record_account_care, dispatch_uid=uid)

        assert response.status_code == 302
        account.refresh_from_db()
        assert account.email == "elsewhere@example.net"
        assert not Action.objects.exists()


@pytest.mark.django_db
class TestChangingAnEmailMovesTheSignInAddress:
    @pytest.mark.parametrize("role", PEOPLE_CARE_ROLES)
    def test_the_old_address_goes_and_the_new_one_is_primary_and_unverified(
        self, client, role
    ):
        from allauth.account.models import EmailAddress

        client.force_login(role_holder(role, "people-care@example.com"))
        account = account_of_kind("claimed")
        EmailAddress.objects.create(
            user=account, email=account.email, primary=True, verified=True
        )
        EmailAddress.objects.create(
            user=account, email="spare@example.org", primary=False, verified=True
        )
        url = reverse("admin:contributors_person_change", args=[account.pk])
        data = unchanged_change_form_data(client.get(url))
        data["email"] = "elsewhere@example.net"

        assert client.post(url, data).status_code == 302

        addresses = {a.email: a for a in EmailAddress.objects.filter(user=account)}
        assert set(addresses) == {"elsewhere@example.net", "spare@example.org"}
        assert addresses["elsewhere@example.net"].primary is True
        assert addresses["elsewhere@example.net"].verified is False
        assert addresses["spare@example.org"].primary is False

    def test_a_profile_with_no_sign_in_addresses_gets_none(self, admin_client):
        from allauth.account.models import EmailAddress

        profile = Person.objects.create_unclaimed(first_name="Lena", last_name="H")
        url = reverse("admin:contributors_person_change", args=[profile.pk])
        data = unchanged_change_form_data(admin_client.get(url))
        data["email"] = "lena@example.net"

        assert admin_client.post(url, data).status_code == 302

        assert not EmailAddress.objects.filter(user=profile).exists()
