"""The limits on how often a caller may use the API, the autocomplete addresses and

the search.

Each kind of caller has two limits, one over a short window to stop a burst and one over
a day. Every rate is read from ``REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]`` under the
scope named on its class.
"""

import math

from django.core.exceptions import ImproperlyConfigured
from rest_framework.throttling import AnonRateThrottle, UserRateThrottle


def seconds_to_wait(request, view, throttle_classes):
    """Return how long a caller must wait before the request is answered,

    if it is refused.

    Args:
        request: The request being answered.
        view: The view answering it.
        throttle_classes: The throttles that apply to the view.

    Returns:
        ``None`` when every throttle allows the request, otherwise the whole seconds to
        wait, at least one.
    """
    throttles = [throttle() for throttle in throttle_classes]
    refused = [t for t in throttles if not t.allow_request(request, view)]
    if not refused:
        return None
    waits = [wait for t in refused if (wait := t.wait())]
    return math.ceil(max(waits, default=1))


class DefaultRateMixin:
    """Fall back to the class's ``default_rate`` when the settings lack its scope.

    Attributes:
        default_rate: The rate used when the settings do not give one for the scope.
    """

    default_rate = ""

    def get_rate(self):
        """Return the configured rate, or the default when the scope is not configured.

        Returns:
            The rate as ``"number/period"``.
        """
        try:
            return super().get_rate()
        except ImproperlyConfigured:
            return self.default_rate


class AnonBurstThrottle(AnonRateThrottle):
    """Limit an anonymous caller over a short window."""

    scope = "anon_burst"


class AnonDailyThrottle(AnonRateThrottle):
    """Limit an anonymous caller over a day."""

    scope = "anon_day"


class SignedInThrottle(UserRateThrottle):
    """Count only callers who are signed in, by who they are.

    Django REST framework's own class also counts an anonymous caller, by address. The
    anonymous throttles count those callers, so counting them here would stop them at
    the signed-in rate whenever it is the lower one.
    """

    def get_cache_key(self, request, view):
        """Return the caller's key, or none for an anonymous caller.

        Args:
            request: The request being answered.
            view: The view answering it.

        Returns:
            The cache key counting this person's requests, or ``None`` when the caller
            is not signed in.
        """
        if not (request.user and request.user.is_authenticated):
            return None
        return super().get_cache_key(request, view)


class UserBurstThrottle(SignedInThrottle):
    """Limit a signed-in caller over a short window."""

    scope = "user_burst"


class UserDailyThrottle(SignedInThrottle):
    """Limit a signed-in caller over a day."""

    scope = "user_day"


class SearchAnonBurstThrottle(DefaultRateMixin, AnonBurstThrottle):
    """Limit a visitor of the site search over a short window."""

    scope = "search_anon_burst"
    default_rate = "30/minute"


class SearchPanelAnonBurstThrottle(DefaultRateMixin, AnonBurstThrottle):
    """Limit a visitor over a short window to the search dialog's results.

    The dialog asks for results as a person types, many times for each search they mean,
    so it has a rate of its own, higher than the results page's.
    """

    scope = "search_panel_anon_burst"
    default_rate = "120/minute"


class SearchAnonDailyThrottle(DefaultRateMixin, AnonDailyThrottle):
    """Limit a visitor of the site search over a day."""

    scope = "search_anon_day"
    default_rate = "1000/day"
