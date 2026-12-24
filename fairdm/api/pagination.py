"""FairDM API pagination classes."""

from django.conf import settings
from rest_framework.pagination import PageNumberPagination
from rest_framework.settings import api_settings


class FairDMPagination(PageNumberPagination):
    """Standard pagination for FairDM API endpoints.

    The default page size is ``REST_FRAMEWORK["PAGE_SIZE"]`` and the largest a caller
    may ask for is ``FAIRDM_API_MAX_PAGE_SIZE``, or ``FAIRDM_API_ANON_MAX_PAGE_SIZE``
    when it is lower and the caller is not signed in. All are read when a request is
    answered, so a change to any of these settings changes the API.

    Response format::

        {
            "count": 100,
            "next": "http://example.com/api/v1/projects/?page=2",
            "previous": null,
            "results": [...],
        }

    Query parameters:
        - ``page``: page number (1-based)
        - ``page_size``: number of results per page, up to the largest page size
    """

    page_size_query_param = "page_size"

    # Properties, not class attributes, so each is read from the settings when used.
    @property
    def page_size(self) -> int | None:  # type: ignore[override]
        """The number of records in a page when the caller does not ask for another."""
        return api_settings.PAGE_SIZE

    def get_page_size(self, request) -> int | None:
        """Return the page size the caller asked for,

        held to the ceiling that applies to them.

        Args:
            request: The request being answered.

        Returns:
            The requested size up to ``FAIRDM_API_MAX_PAGE_SIZE``, and for a caller who
            is not signed in up to ``FAIRDM_API_ANON_MAX_PAGE_SIZE`` as well.
        """
        size = super().get_page_size(request)
        if size and not request.user.is_authenticated:
            anon_max = settings.FAIRDM_API_ANON_MAX_PAGE_SIZE
            return min(size, anon_max)  # type: ignore[misc,no-any-return]
        return size

    @property
    def max_page_size(self) -> int | None:  # type: ignore[override]
        """The most records a caller may ask for in one page."""
        return settings.FAIRDM_API_MAX_PAGE_SIZE  # type: ignore[misc,no-any-return]
