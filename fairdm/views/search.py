"""The site search's two addresses, which refuse a visitor who searches too often.

django-mvp draws the search page and the dialog's results. These views check the
visitor's limits first and then hand the request to django-mvp's own views, so a refused
request runs no search.
"""

from django.http import HttpResponse
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _
from mvp.search import views as mvp_views

from fairdm.throttling import (
    SearchAnonBurstThrottle,
    SearchAnonDailyThrottle,
    SearchPanelAnonBurstThrottle,
    seconds_to_wait,
)

#: The limits on one visitor of the results page. A signed-in person is not limited.
PAGE_THROTTLES = (SearchAnonBurstThrottle, SearchAnonDailyThrottle)

#: The limits on one visitor of the dialog's results. The daily count is shared with the
#: page.
PANEL_THROTTLES = (SearchPanelAnonBurstThrottle, SearchAnonDailyThrottle)

MESSAGE = _("Too many searches. Try again in a moment.")


def refusal(request, view, throttles, *, as_fragment=False):
    """Return the answer to a visitor who is over a limit,

    or ``None`` when they are not.

    Args:
        request: The request being answered.
        view: The view answering it, or ``None`` for a function view.
        throttles: The throttle classes that apply to the address.
        as_fragment: Answer with the message as an HTML fragment and status 200 instead
            of a plain-text 429.

    Returns:
        A response with a ``Retry-After`` header, or ``None``.
    """
    wait = seconds_to_wait(request, view, throttles)
    if wait is None:
        return None
    if as_fragment:
        response = HttpResponse(
            format_html('<p class="mvp-search-empty" role="status">{}</p>', MESSAGE)
        )
    else:
        response = HttpResponse(str(MESSAGE), status=429, content_type="text/plain")
    response["Retry-After"] = str(wait)
    return response


class SearchView(mvp_views.SearchView):
    """The results page, limited per visitor."""

    def dispatch(self, request, *args, **kwargs):
        """Refuse a visitor over a limit, before anything is searched."""
        return refusal(request, self, PAGE_THROTTLES) or super().dispatch(
            request, *args, **kwargs
        )


def search_panel(request):
    """Render what the search dialog shows, for a visitor who is within the limits.

    Args:
        request: The request, whose ``q`` parameter holds the query.

    Returns:
        The dialog's results, or the message that the visitor is over a limit.
    """
    # The dialog's htmx swaps no 4xx answer (its default response handling treats them
    # as errors and leaves the dialog as it was), so a visitor over a limit would see it
    # stop without a word. The message goes back as a fragment with status 200 instead;
    # the Retry-After header still says when to try again.
    return refusal(
        request, None, PANEL_THROTTLES, as_fragment=True
    ) or mvp_views.search_panel(request)
