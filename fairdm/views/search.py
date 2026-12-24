"""The site search's two addresses, which refuse a visitor who searches too often.

django-mvp draws the search page and the dialog's results. These views check the visitor's
limits first and then hand the request to django-mvp's own views, so a refused request runs no
search.
"""

from django.http import HttpResponse
from django.utils.translation import gettext as _
from mvp.search import views as mvp_views

from fairdm.throttling import (
    SearchAnonBurstThrottle,
    SearchAnonDailyThrottle,
    seconds_to_wait,
)

#: The limits on one visitor of the site search. A signed-in person is not limited.
THROTTLE_CLASSES = (SearchAnonBurstThrottle, SearchAnonDailyThrottle)


def refusal(request, view):
    """Return the answer to a visitor who is over a limit, or ``None`` when they are not.

    Args:
        request: The request being answered.
        view: The view answering it, or ``None`` for a function view.

    Returns:
        A 429 response with a ``Retry-After`` header, or ``None``.
    """
    wait = seconds_to_wait(request, view, THROTTLE_CLASSES)
    if wait is None:
        return None
    response = HttpResponse(
        _("Too many searches. Try again in a moment."),
        status=429,
        content_type="text/plain",
    )
    response["Retry-After"] = str(wait)
    return response


class SearchView(mvp_views.SearchView):
    """The results page, limited per visitor."""

    def dispatch(self, request, *args, **kwargs):
        """Refuse a visitor over a limit, before anything is searched."""
        return refusal(request, self) or super().dispatch(request, *args, **kwargs)


def search_panel(request):
    """Render what the search dialog shows, for a visitor who is within the limits.

    Args:
        request: The request, whose ``q`` parameter holds the query.

    Returns:
        The dialog's results, or a 429 response when the visitor is over a limit.
    """
    return refusal(request, None) or mvp_views.search_panel(request)
