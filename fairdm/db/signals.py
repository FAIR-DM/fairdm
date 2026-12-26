"""Database settings every connection is given when it opens."""

from django.db.backends.signals import connection_created
from django.dispatch import receiver

from fairdm.core.searching import SEARCH_SIMILARITY


@receiver(connection_created, dispatch_uid="fairdm-search-similarity")
def set_search_similarity(sender, connection, **kwargs):
    """Tell PostgreSQL how alike two words must be for the search to match them.

    The trigram operators the search uses read their threshold from this session
    setting, and PostgreSQL's own default is stricter than a mistyped word needs.

    Args:
        sender: The database backend class.
        connection: The connection that opened.
        **kwargs: Other arguments of the signal, unused.
    """
    if connection.vendor != "postgresql":
        return
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT set_config('pg_trgm.word_similarity_threshold', %s, false)",
            [str(SEARCH_SIMILARITY)],
        )
