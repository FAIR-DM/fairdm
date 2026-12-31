"""Factories for the contributors app's models.

These factory_boy factories create test instances of the contributors app's
models: the account (``UserFactory``), the two
concrete contributor types (``PersonFactory``, ``OrganizationFactory``) and
the generic base (``ContributorFactory``), an organisation membership
(``AffiliationFactory``), a request to manage an organisation
(``OrganizationRequestFactory``), and a credit linking a contributor to a research
object (``ContributionFactory``). Layout matches ``fairdm.factories.core``:
one class per model, defaults that satisfy ``full_clean()`` with no further
arguments, and every factory re-exported from ``fairdm.factories``.
"""

import functools

import factory
from django.contrib.auth import get_user_model
from django.contrib.contenttypes.models import ContentType
from factory.declarations import SubFactory
from factory.django import DjangoModelFactory
from factory.faker import Faker

from fairdm.contributors.models import (
    Affiliation,
    Contribution,
    Contributor,
    ContributorIdentifier,
    Organization,
    OrganizationRequest,
    Person,
)
from fairdm.core.vocabularies import ORCID

from .utils import ConceptFieldFactory

User = get_user_model()


class UserFactory(DjangoModelFactory):
    """Factory for creating Django User instances.

    Note: Person model uses email as USERNAME_FIELD, not username.
    The username field is set to __str__ property in Person model.
    """

    class Meta:
        model = User

    email = factory.Sequence(lambda n: f"user{n}@example.com")
    first_name = "Test"
    last_name = "User"
    is_active = True
    is_staff = False
    is_superuser = False

    @factory.post_generation
    def password(obj, create, extracted, **kwargs):
        """Set password after user creation."""
        if not create:
            return
        password = extracted if extracted else "password123"
        obj.set_password(password)
        obj.save()


class ContributorFactory(DjangoModelFactory):
    """Factory for the fields common to every concrete contributor type.

    PersonFactory and OrganizationFactory build on this rather than duplicating
    these declarations; the preferred name is a sequence, not a random Faker
    value, so that ordering by name is stable across a test run.

    Image is opt-in (issue #323): omitted writes no file, ``with_image=True``
    generates a placeholder, ``image=<file>`` uses that file directly.
    """

    class Meta:
        model = Contributor

    class Params:
        # No image unless a test asks for one (#323).
        with_image = factory.Trait(
            image=factory.django.ImageField(width=400, height=400, color="blue"),
        )

    name = factory.Sequence(lambda n: f"Contributor {n}")
    profile = Faker("text", max_nb_chars=300)


class PersonFactory(ContributorFactory):
    """Factory for creating Person instances.

    Defaults to an unclaimed instance with an unusable password - a contributor
    added for attribution alone is the common case (Article I, issue #227). Pass
    `password=...` for a claimed-looking instance, or set `is_claimed`/`is_active`
    explicitly.

    The email is a sequence, so every call builds a new person, whatever the
    names. Pass an `email` that is already in use to get that person back.
    """

    class Meta:
        model = Person
        django_get_or_create = ["email"]

    email = factory.Sequence(lambda n: f"person{n}@fakeuser.org")
    first_name = Faker("first_name")
    last_name = Faker("last_name")
    is_active = True

    @factory.post_generation
    def password(obj, create, extracted, **kwargs):
        """Set the given password, or leave the instance with an unusable one."""
        if not create:
            return
        if extracted:
            obj.set_password(extracted)
        else:
            obj.set_unusable_password()
        obj.save()


class OrganizationFactory(ContributorFactory):
    """Factory for creating Organization instances."""

    class Meta:
        model = Organization


class ContributorIdentifierFactory(ConceptFieldFactory):
    """Factory for creating ContributorIdentifier instances.

    ``AbstractIdentifier.value`` carries a database-level uniqueness constraint across
    every identifier-bearing record, not just other ContributorIdentifiers, so it is a
    sequence rather than a fixed or random value (Article I).

    ``related`` has no default: pass ``ContributorIdentifierFactory(related=person)``.
    """

    class Meta:
        model = ContributorIdentifier

    type = ORCID
    # An ORCID iD with the check digit ISO 7064 MOD 11-2 gives its first fifteen digits.
    value = factory.Sequence(
        lambda n: (
            lambda digits, check: (
                f"{digits[:4]}-{digits[4:8]}-{digits[8:12]}-{digits[12:]}"
                f"{'X' if check == 10 else check}"
            )
        )(
            digits := f"00000001{n:07d}",
            (12 - functools.reduce(lambda t, d: (t + int(d)) * 2, digits, 0) % 11) % 11,
        )
    )


class AffiliationFactory(DjangoModelFactory):
    """Factory for creating Affiliation instances.

    Defaults to a current, plain member membership: a start date is set and
    no end date, and the type is the plain member level rather than pending,
    admin or owner.
    """

    class Meta:
        model = Affiliation

    person = SubFactory(PersonFactory)
    organization = SubFactory(OrganizationFactory)
    type = Affiliation.MembershipType.MEMBER
    start_date = "2020"


class OrganizationRequestFactory(DjangoModelFactory):
    """Factory for creating OrganizationRequest instances.

    Defaults to a waiting request that gives an address at the organization and goes
    to its managers.
    """

    class Meta:
        model = OrganizationRequest

    person = SubFactory(PersonFactory)
    organization = SubFactory(OrganizationFactory)
    evidence = OrganizationRequest.Evidence.EMAIL_DOMAIN
    evidence_detail = factory.Sequence(lambda n: f"requester{n}@example.org")
    goes_to = OrganizationRequest.GoesTo.MANAGERS


class ContributionFactory(DjangoModelFactory):
    """Factory for creating Contribution instances.

    The content_object can optionally be provided when creating a Contribution.
    If not provided, a default Project will be created.

    Attributes:
        contributor: The contributor credited, a new Person by default.

    Example:
        contribution = ContributionFactory()  # Creates with default Project
        contribution = ContributionFactory(content_object=my_dataset)  # Custom object
    """

    class Meta:
        model = Contribution
        exclude = ["content_object"]

    contributor = SubFactory(PersonFactory)

    @factory.lazy_attribute
    def content_object(self):
        """Create a default Project as the credited object."""
        from fairdm.factories import ProjectFactory

        return ProjectFactory()

    @factory.lazy_attribute
    def content_type(self):
        """Use the content type of ``content_object``."""
        if self.content_object:
            return ContentType.objects.get_for_model(self.content_object)
        return None

    @factory.lazy_attribute
    def object_id(self):
        """Use the id of ``content_object``."""
        if self.content_object:
            return self.content_object.id
        return None
