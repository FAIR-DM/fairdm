"""The indexes that make a case-insensitive substring search fast."""

from django.contrib.postgres.indexes import GinIndex, OpClass
from django.db.models import TextField
from django.db.models.functions import Cast, Upper


def trigram_index(field, name):
    """Return the index that ``icontains`` on a field reads.

    PostgreSQL runs ``icontains`` as ``UPPER(column::text) LIKE UPPER(pattern)``, so an
    index on the bare column is never used. This one is on the same expression, and it
    needs the ``pg_trgm`` extension. A model lists it in its own ``Meta.indexes``,
    because a ``Meta`` that sets ``indexes`` replaces an inherited list.

    Args:
        field: The name of a field that is searched as text: a ``CharField``, a
            ``TextField``, a ``UUIDField`` or a ``JSONField``.
        name: The index name, 30 characters or fewer.

    Returns:
        A GIN index on the field's upper-cased text with trigram operators.
    """
    return GinIndex(
        OpClass(Upper(Cast(field, TextField())), name="gin_trgm_ops"), name=name
    )
