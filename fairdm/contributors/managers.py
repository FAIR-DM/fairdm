"""Managers and querysets for people, affiliations and contributions."""

from django.contrib.auth.models import BaseUserManager
from django.contrib.contenttypes.models import ContentType
from django.db import models
from guardian.conf import settings as guardian_settings
from ordered_model.models import OrderedModelManager, OrderedModelQuerySet

from fairdm.db.models import PrefetchPolymorphicManager, PrefetchPolymorphicQuerySet
from fairdm.location.managers import LocatedQuerySet


class OrganizationQuerySet(LocatedQuerySet, PrefetchPolymorphicQuerySet):
    """Organization queryset with the lookups that find organizations by where they are."""


class PersonQuerySet(PrefetchPolymorphicQuerySet):
    """Person queryset with a filter for each claim and account state."""

    def real(self):
        """Exclude superusers and the django-guardian anonymous user.

        Returns:
            Persons that are neither superusers nor django-guardian's anonymous user,
            whose email is ``ANONYMOUS_USER_NAME``.
        """
        return self.exclude(is_superuser=True).exclude(
            email=guardian_settings.ANONYMOUS_USER_NAME
        )

    def active(self):
        """Filter to active persons.

        Returns:
            Persons with ``is_active`` true.
        """
        return self.filter(is_active=True)

    def inactive(self):
        """Filter to deactivated accounts, whatever their claim status or email.

        Returns:
            Persons with ``is_active`` false.
        """
        return self.filter(is_active=False)

    def claimed(self):
        """Filter to active persons who have claimed their accounts.

        A deactivated account is never claimed here, even though its flag is still true.

        Returns:
            Persons with ``is_active`` and ``is_claimed`` true.
        """
        return self.filter(is_active=True, is_claimed=True)

    def unclaimed(self):
        """Filter to persons who have not claimed their accounts.

        This covers both ghost profiles and invited profiles.

        Returns:
            Persons with ``is_claimed`` false.
        """
        return self.filter(is_claimed=False)

    def ghost(self):
        """Filter to ghost profiles, the attribution-only records made by ``create_unclaimed``.

        Returns:
            Active, unclaimed persons with no email.
        """
        return self.filter(is_active=True, is_claimed=False, email__isnull=True)

    def invited(self):
        """Filter to invited profiles, which have an email but have not been claimed.

        Returns:
            Active, unclaimed persons with an email.
        """
        return self.filter(is_active=True, is_claimed=False, email__isnull=False)

    def claimable(self):
        """Filter to the profiles a person may take over.

        A profile is claimable when it is active, unclaimed, has never signed in, has
        not been withheld at its owner's request and is not a superuser's.

        Returns:
            The profiles nobody has taken over and nobody has asked to keep private.
        """
        return self.filter(
            is_active=True,
            is_claimed=False,
            last_login__isnull=True,
            is_superuser=False,
            withheld__isnull=True,
        )

    def claimable_by(self, email):
        """Filter to the claimable profiles credited under an email address.

        The address is compared without regard to letter case or surrounding spaces.

        Args:
            email: The address a person signed up with or confirmed.

        Returns:
            The claimable profiles with that address, none when it is empty.
        """
        address = (email or "").strip()
        if not address:
            return self.none()
        return self.claimable().filter(email__iexact=address)

    def for_cards(self):
        """Prefetch everything a person's card reads, so a listing costs no query per person.

        The card reads the person's identifiers, sign-in accounts, affiliations with their
        organisations, and portal roles.

        Returns:
            The queryset with those relations prefetched.
        """
        return self.prefetch_related(
            "identifiers",
            "socialaccount_set",
            "affiliations__organization",
            "groups",
        )


class UserManager(
    BaseUserManager,
    PrefetchPolymorphicManager.from_queryset(PersonQuerySet),  # type: ignore[misc]
):
    """Manager for the Person model, which has no username field.

    The state filters come from ``PersonQuerySet``.
    """

    use_in_migrations = False

    def _create_user(self, email, password, **extra_fields):
        """Create and save a user with the given email and password.

        Args:
            email: The user's email, which is required.
            password: The password. None sets an unusable password.
            **extra_fields: Other model fields.

        Returns:
            The saved user.

        Raises:
            ValueError: The email is empty.
        """
        if not email:
            raise ValueError("The given email must be set")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra_fields):
        """Create and save a non-staff person with the given email and password.

        Args:
            email: The person's email.
            password: The password. None sets an unusable password.
            **extra_fields: Other model fields.

        Returns:
            The saved person.
        """
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email, password=None, **extra_fields):
        """Create and save a staff superuser with the given email and password.

        Args:
            email: The user's email.
            password: The password. None sets an unusable password.
            **extra_fields: Other model fields.

        Returns:
            The saved superuser.

        Raises:
            ValueError: ``is_staff`` or ``is_superuser`` is passed as false.
        """
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")

        return self._create_user(email, password, **extra_fields)

    def create_unclaimed(self, first_name: str, last_name: str, **extra_fields):
        """Create a ghost profile: an active, unclaimed person with no email and an unusable password.

        Args:
            first_name: Given name.
            last_name: Family name.
            **extra_fields: Any other Contributor or Person fields.

        Returns:
            The saved person.
        """
        extra_fields["email"] = None
        extra_fields["is_claimed"] = False
        extra_fields["is_active"] = True
        extra_fields["first_name"] = first_name
        extra_fields["last_name"] = last_name
        extra_fields.setdefault("name", f"{first_name} {last_name}".strip())

        user = self.model(**extra_fields)
        user.set_unusable_password()  # type: ignore[attr-defined]
        user.save(using=self._db)
        return user


class AffiliationQuerySet(models.QuerySet):
    """Affiliation queryset with filters for primary, current, past and owner affiliations."""

    def primary(self):
        """Return the affiliation marked primary.

        Returns:
            The primary affiliation, or None when none is set.
        """
        return self.filter(is_primary=True).first()

    def current(self):
        """Filter to current affiliations, which have no end date.

        Returns:
            Affiliations with ``end_date`` null.
        """
        return self.filter(end_date__isnull=True)

    def past(self):
        """Filter to past affiliations, which have an end date.

        Returns:
            Affiliations with ``end_date`` set.
        """
        return self.filter(end_date__isnull=False)

    def owners(self):
        """Filter to current owner affiliations.

        Ownership is defined here once: a current affiliation (see :meth:`current`) of
        type OWNER. An ended OWNER affiliation confers no ownership.

        Returns:
            Current affiliations with type OWNER.
        """
        from fairdm.contributors.models import Affiliation

        return self.current().filter(type=Affiliation.MembershipType.OWNER)

    def managers(self):
        """Filter to the current affiliations that can manage the organization.

        These are the current owners (see :meth:`owners`) and the current
        administrators. A caller that asks who could vouch for a person leaves that
        person out.

        Returns:
            Current affiliations of type OWNER or ADMIN.
        """
        from fairdm.contributors.models import Affiliation

        return self.current().filter(
            type__in=[
                Affiliation.MembershipType.OWNER,
                Affiliation.MembershipType.ADMIN,
            ]
        )


class AffiliationManager(
    models.Manager.from_queryset(AffiliationQuerySet),  # type: ignore[misc]
):
    """Manager for the Affiliation model, exposing the ``AffiliationQuerySet`` filters.

    ``primary()`` returns one affiliation or None, so it cannot be chained further.
    """


class ContributionQuerySet(OrderedModelQuerySet):
    """Contribution queryset with filters by role, entity and contributor."""

    def cited(self):
        """Filter contributions to those the record's citation and creator lists name.

        An organization is always named, and a person is named unless their credit
        leaves them out of the citation.

        Returns:
            Contributions whose ``in_citation`` is on.
        """
        return self.filter(in_citation=True)

    def by_role(self, role: str):
        """Filter contributions to those holding a role.

        Args:
            role: The address of a concept in the contributor roles vocabulary.

        Returns:
            Contributions with that role.
        """
        return self.filter(roles__uri=role)

    def for_entity(self, obj):
        """Filter contributions to those credited on one object.

        Args:
            obj: A model instance, such as a project or dataset, that contributions point at.

        Returns:
            Contributions for that object.
        """
        content_type = ContentType.objects.get_for_model(obj)
        return self.filter(content_type=content_type, object_id=obj.pk)

    def by_contributor(self, contributor):
        """Filter contributions to those by one contributor across all objects.

        Args:
            contributor: The contributor.

        Returns:
            Contributions by that contributor.
        """
        return self.filter(contributor=contributor)

    def people(self):
        """Filter contributions to those of people, in the order the record names them.

        The kind is read from the contributor's polymorphic content type, so no contributor is
        loaded.

        Returns:
            Contributions whose contributor is a ``Person``, ordered by ``order`` then ``pk``.
        """
        from fairdm.contributors.models import Person

        return self.filter(
            contributor__polymorphic_ctype=ContentType.objects.get_for_model(Person)
        ).order_by("order", "pk")

    def organizations(self):
        """Filter contributions to those of organizations, in the order the record names them.

        The kind is read from the contributor's polymorphic content type, so no contributor is
        loaded.

        Returns:
            Contributions whose contributor is an ``Organization``, ordered by ``order`` then
            ``pk``.
        """
        from fairdm.contributors.models import Organization

        return self.filter(
            contributor__polymorphic_ctype=ContentType.objects.get_for_model(
                Organization
            )
        ).order_by("order", "pk")


class ContributionManager(
    OrderedModelManager.from_queryset(ContributionQuerySet),  # type: ignore[misc]
):
    """Manager for the Contribution model, with the ordered-model methods and the ``ContributionQuerySet`` filters."""


class OrganizationRequestManager(models.Manager):
    """Queries about requests to manage an organization."""

    def waiting_for(self, decider):
        """Return the requests that wait for one kind of decider, the oldest first.

        Args:
            decider: Who decides, a value of ``OrganizationRequest.GoesTo``.

        Returns:
            A queryset of pending requests with the person and the organization
            fetched.
        """
        return (
            self.filter(status="pending", goes_to=decider)
            .select_related("person", "organization")
            .order_by("added")
        )
