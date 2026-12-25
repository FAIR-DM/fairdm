"""The limits on how often one caller may use the autocomplete addresses.

They count callers the way the API's limits do, and each has a scope of its own, so a person
typing into a search box does not use up an API allowance. Every rate is read from
``REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]`` under the scope named on its class. A portal that
replaced that dictionary without these scopes is limited at the class's ``default_rate``.
"""

from fairdm.throttling import (
    AnonBurstThrottle,
    AnonDailyThrottle,
    DefaultRateMixin,
    UserBurstThrottle,
    UserDailyThrottle,
)


class AutocompleteAnonBurstThrottle(DefaultRateMixin, AnonBurstThrottle):
    """Limit a visitor over a short window."""

    scope = "autocomplete_anon_burst"
    default_rate = "60/minute"


class AutocompleteAnonDailyThrottle(DefaultRateMixin, AnonDailyThrottle):
    """Limit a visitor over a day."""

    scope = "autocomplete_anon_day"
    default_rate = "5000/day"


class AutocompleteUserBurstThrottle(DefaultRateMixin, UserBurstThrottle):
    """Limit a signed-in caller over a short window."""

    scope = "autocomplete_user_burst"
    default_rate = "240/minute"


class AutocompleteUserDailyThrottle(DefaultRateMixin, UserDailyThrottle):
    """Limit a signed-in caller over a day."""

    scope = "autocomplete_user_day"
    default_rate = "50000/day"
