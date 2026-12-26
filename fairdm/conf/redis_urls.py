"""Helper that gives each use of Redis its own database, from the one ``REDIS_URL``."""

from urllib.parse import urlsplit, urlunsplit


def with_database(url: str, database: int) -> str:
    """Return ``url`` pointing at Redis database number ``database``.

    Only the path changes. Credentials, host, port and query string stay as written.

    Args:
        url: A ``redis://`` or ``rediss://`` URL, with or without a database in its
            path. An empty string means Redis is not configured.
        database: The database number to select.

    Returns:
        The URL with ``/<database>`` as its path. An empty ``url`` is returned
        unchanged, and so is any URL whose scheme is not ``redis`` or ``rediss``, such
        as a ``unix://`` socket or ``redis+sentinel://`` URL, which name their
        database in the query string or the path.
    """
    if not url:
        return url
    parts = urlsplit(url)
    if parts.scheme not in ("redis", "rediss"):
        return url
    return urlunsplit(parts._replace(path=f"/{database}"))
