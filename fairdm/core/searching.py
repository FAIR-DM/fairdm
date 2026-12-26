"""The fields each kind of record is searched by, and the one search that reads them.

A list's search box, the pickers that choose a record, the site search, the API's
lists and a registered type's own search fields all read the fields from here, so a
record found on one surface is found on the others. :class:`RankedSearchFilter` is the
search itself: every list and the site search run it, so the same text finds the same
records in the same order everywhere.
"""

from functools import reduce
from operator import add

from django.contrib.postgres.search import TrigramWordSimilarity
from django.db.models import Case, FloatField, Q, TextField, Value, When
from django.db.models.constants import LOOKUP_SEP
from django.db.models.functions import Cast, Greatest, Upper
from mvp.filters import SearchFilter

#: How alike a word and a word of a field must be to match, from 0 (nothing in common)
#: to 1 (the same). ``pg_trgm`` reads it from its ``word_similarity_threshold``
#: setting, which each database connection is given when it opens
#: (``fairdm.db.signals``). A typed word that is only the start of a word scores the
#: share of its letter triples the word holds.
SEARCH_SIMILARITY = 0.4

#: The rank a record scores for a word found only in a field of another table, which
#: holds no similarity score. It sits below a close match in the record's own fields.
JOINED_RANK = 0.3

#: Fields that hold an identifier. A mistyped identifier names another record, so these
#: match as substrings only, and never by how alike they look.
IDENTIFIER_FIELDS = frozenset({"uuid", "local_id"})


class SearchFields:
    """The ORM paths each kind is searched by, as case-insensitive substrings.

    A registered sample or measurement type is searched by its kind's paths and by its
    own ``search_fields`` as well.

    Attributes:
        project: A project's name, portal ID and external identifiers.
        dataset: A dataset's name, portal ID, external identifiers, descriptions and
            keywords.
        sample: A sample's name, local ID and portal ID.
        measurement: A measurement's name, local ID and portal ID.
        person: A person's name and alternative names.
        organization: An organisation's name and alternative names.
    """

    project = ("name", "uuid", "identifiers__value")
    dataset = (
        "name",
        "uuid",
        "identifiers__value",
        "descriptions__value",
        "keywords__search_text",
    )
    sample = ("name", "local_id", "uuid")
    measurement = ("name", "local_id", "uuid")
    person = ("name", "alternative_names")
    organization = ("name", "alternative_names")

    @staticmethod
    def icontains(fields):
        """Return the lookups that match each path as a case-insensitive substring.

        Args:
            fields: ORM paths, such as ``("name", "uuid")``.

        Returns:
            A list of lookups, such as ``["name__icontains", "uuid__icontains"]``.
        """
        return [f"{field}__icontains" for field in fields]


class RankedSearchFilter(SearchFilter):
    """Match each typed word to the words of the searched fields, closest first.

    A record matches when any typed word appears inside a field, or is close to a
    word of one: the start of the word, or the word with a letter wrong. Fields of
    the record's own table are matched with the trigram operators ``pg_trgm`` indexes
    (``fairdm.db.indexes.trigram_index``) and ranked by how close the best word
    comes. A field reached through a relation matches as a plain substring and ranks
    below a close match, so a record is never repeated for each row it matches.

    The result is ordered closest first, then by ``ordering``, which ends with the
    primary key so that a page of results is stable. A sort the person chooses is
    applied after the search and replaces this order.

    Args:
        *args: Passed to ``SearchFilter``.
        fields: The ORM paths to search, such as ``"name"`` or ``"identifiers__value"``.
        ordering: The columns that decide between records that match equally.
        **kwargs: Passed to ``SearchFilter``.

    Attributes:
        ordering: The columns that decide between records that match equally.
    """

    def __init__(self, *args, ordering=("name", "pk"), **kwargs):
        super().__init__(*args, **kwargs)
        self.ordering = tuple(ordering)

    def filter(self, qs, value):
        """Keep the records that match some word of ``value`` and rank them.

        Args:
            qs: The queryset to narrow.
            value: The search term.

        Returns:
            The matching records, each once, closest first, each carrying
            ``search_rank``; or ``qs`` unchanged for an empty term or no fields.
        """
        words = (value or "").split()[: self.max_words]
        if not words or not self.search_fields:
            return qs
        own = [path for path in self.search_fields if LOOKUP_SEP not in path]
        exact = {path for path in own if path in IDENTIFIER_FIELDS}
        joined = [path for path in self.search_fields if LOOKUP_SEP in path]
        texts = {
            f"search_text_{number}": Upper(Cast(path, TextField()))
            for number, path in enumerate(own)
        }
        qs = qs.annotate(**texts)
        exact_aliases = {
            alias for path, alias in zip(own, texts, strict=True) if path in exact
        }
        matches = Q()
        ranks = []
        for word in words:
            upper = word.upper()
            found_in_joined = self.joined_match(qs.model, joined, word)
            for path, alias in zip(own, texts, strict=True):
                matches |= Q(**{f"{alias}__contains": upper})
                if path not in exact:
                    matches |= Q(**{f"{alias}__trigram_word_similar": upper})
            if found_in_joined is not None:
                matches |= found_in_joined
            ranks.append(self.word_rank(texts, exact_aliases, upper, found_in_joined))
        rank = reduce(add, ranks) / len(ranks)
        return (
            qs.filter(matches)
            .annotate(search_rank=rank)
            .order_by("-search_rank", *self.ordering)
        )

    @staticmethod
    def joined_match(model, paths, word):
        """Return the condition that the word is inside a field of another table.

        Args:
            model: The model the records are of.
            paths: The searched paths that go through a relation.
            word: One typed word.

        Returns:
            A condition on the primary key, or ``None`` when no path goes through a
            relation. A subquery keeps the join from repeating a record.
        """
        if not paths:
            return None
        condition = Q()
        for path in paths:
            condition |= Q(**{f"{path}__icontains": word})
        return Q(pk__in=model._base_manager.filter(condition).values("pk"))

    @staticmethod
    def word_rank(texts, exact_aliases, upper, found_in_joined):
        """Return how close a record comes to one typed word, from 0 to 1.

        Args:
            texts: The upper-cased text annotations of the record's own fields.
            exact_aliases: The annotations of identifier fields, scored 1 when they hold
                the word and 0 otherwise.
            upper: The typed word in capitals.
            found_in_joined: The condition that a field of another table holds the word,
                or ``None``.

        Returns:
            An expression: the best similarity over the record's own fields, or
            ``JOINED_RANK`` when only a related field holds the word.
        """
        scores = [Value(0.0, output_field=FloatField())]
        for alias in texts:
            if alias in exact_aliases:
                scores.append(
                    Case(
                        When(**{f"{alias}__contains": upper}, then=Value(1.0)),
                        default=Value(0.0),
                        output_field=FloatField(),
                    )
                )
            else:
                scores.append(TrigramWordSimilarity(upper, alias))
        if found_in_joined is not None:
            scores.append(
                Case(
                    When(found_in_joined, then=Value(JOINED_RANK)),
                    default=Value(0.0),
                    output_field=FloatField(),
                )
            )
        return Greatest(*scores)
