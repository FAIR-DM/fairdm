"""Faker provider and helpers used by the FairDM factories."""

import logging
import random

import factory
import faker
from controlled_vocabularies.fields import ConceptField
from factory.django import DjangoModelFactory
from faker.providers import BaseProvider

logger = logging.getLogger(__name__)


def randint(min_value, max_value):
    """Return a callable that yields a random integer in a range.

    Args:
        min_value: The lowest value the callable can return.
        max_value: The highest value the callable can return.

    Returns:
        A zero-argument callable returning an integer from ``min_value`` to
        ``max_value`` inclusive.
    """
    return lambda: random.randint(min_value, max_value)


class FairDMProvider(BaseProvider):
    """Faker provider with generators for FairDM's geographic, text and date fields."""

    def geo_point(self, **kwargs):
        """Generate a random point as a WKT string.

        Args:
            **kwargs: Passed to ``Faker.latlng``.

        Returns:
            A string of the form ``POINT(<latitude> <longitude>)``.
        """
        fake = faker.Faker()
        coords = fake.latlng(**kwargs)
        return "POINT({} {})".format(*coords)

    def html_paragraphs(self, nb=5, **kwargs):
        """Generate paragraphs of text wrapped in ``<p>`` tags.

        Args:
            nb: The number of paragraphs, or a callable returning it.
            **kwargs: Passed to ``Faker.paragraph``.

        Returns:
            The paragraphs as one HTML string.
        """
        if callable(nb):
            nb = nb()
        fake = faker.Faker()
        pg_list = [fake.paragraph(**kwargs) for _ in range(nb)]
        return "<p>" + "</p><p>".join(pg_list) + "</p>"

    def multiline_text(self, nb=5, **kwargs):
        """Generate paragraphs of plain text separated by blank lines.

        Args:
            nb: The number of paragraphs, or a callable returning it.
            **kwargs: Passed to ``Faker.paragraph``.

        Returns:
            The paragraphs as one string.
        """
        if callable(nb):
            nb = nb()
        fake = faker.Faker()
        pg_list = [fake.paragraph(**kwargs) for _ in range(nb)]
        return "\n\n".join(pg_list)

    def partial_date(self, **kwargs):
        """Generate a date at a random precision.

        Args:
            **kwargs: Passed to ``Faker.date_object``.

        Returns:
            The date formatted as a year, a year and month, or a full date.
        """
        fake = faker.Faker()
        date = fake.date_object(**kwargs)
        fmts = ["%Y", "%Y-%m", "%Y-%m-%d"]
        return date.strftime(random.choice(fmts))

    def random_instance(self, model=None, queryset=None):
        """Pick a random existing record.

        Args:
            model: The model to pick from. All its records are candidates.
            queryset: The records to pick from. Takes precedence over ``model``.

        Returns:
            A random instance, or ``None`` when there are no records.

        Raises:
            ValueError: Neither ``model`` nor ``queryset`` is given.
        """
        if not model and not queryset:
            raise ValueError("Must provide either a model or a queryset")
        qs = (
            (queryset if queryset is not None else model._base_manager.all())
            if model is not None
            else queryset
        )
        if qs is not None:
            return qs.order_by("?").first()
        return None


# Registered on import so every factory can use the provider.
try:
    from factory.faker import Faker

    Faker.add_provider(FairDMProvider)
except ImportError:
    pass


class ConceptFieldFactory(DjangoModelFactory):
    """A factory whose concept fields take the address of a concept as well as the concept.

    A concept field holds a concept's address in its column, but assigning the address itself
    to the field is refused, so an address given for one is stored through the field's column.
    """

    class Meta:
        abstract = True

    @classmethod
    def _adjust_kwargs(cls, **kwargs):
        """Pass each concept field given as an address on as its column's value.

        A value given for the column itself wins over the field's declared default.
        """
        for field in cls._meta.model._meta.concrete_fields:
            if isinstance(field, ConceptField) and isinstance(
                kwargs.get(field.name), str
            ):
                value = kwargs.pop(field.name)
                kwargs.setdefault(field.attname, value)
        return kwargs


def typed_rows(row_factory, name):
    """Return the post-generation declaration that creates a record's typed rows.

    ``ProjectFactory(descriptions=2)`` creates two rows. ``descriptions__types=[...]``
    names the types, which otherwise are the ones the row model's collection offers, in
    order.

    Args:
        row_factory: The factory for the row model, such as
            ``ProjectDescriptionFactory``.
        name: The declaration's name, ``"descriptions"`` or ``"dates"``.

    Returns:
        A ``factory.PostGeneration`` to assign to ``name`` on the record's factory.
    """
    singular = name[:-1]

    def create_rows(obj, create, extracted, **kwargs):
        if not create or not extracted:
            return

        if not isinstance(extracted, int):
            raise TypeError(f"{name} must be an int, got {type(extracted).__name__}")

        valid_types = [
            concept.uri for concept in row_factory._meta.model.get_type_concepts()
        ]
        types = kwargs.get("types", valid_types)

        if "types" in kwargs:
            invalid_types = [t for t in types if t not in valid_types]
            if invalid_types:
                raise ValueError(
                    f"Invalid {singular} types: {invalid_types}. "
                    f"Valid types are: {valid_types}"
                )

        if extracted > len(types):
            raise ValueError(
                f"Cannot create {extracted} {name} with only {len(types)} types "
                f"provided. "
                f"Pass {name}__types=[...] with at least {extracted} types."
            )

        for i in range(extracted):
            row_factory(related=obj, type=types[i])

    return factory.PostGeneration(create_rows)
