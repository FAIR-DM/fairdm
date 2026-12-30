"""Exceptions raised by the contributors services."""

from django.utils.translation import gettext_lazy as _


class ClaimingError(Exception):
    """Signal an expected, user-facing claiming failure.

    Raised for an inactive person, an already claimed person, or a tampered or
    expired token. Unexpected programmer errors raise ``ValueError`` instead.
    """


class AccountCareNotRecorded(Exception):
    """Signal that an account-care action could not be recorded, so it was not done.

    Raised from inside the transaction of the action, which rolls back with it.
    """

    def __init__(self, message=None):
        super().__init__(
            message
            or _(
                "That could not be recorded in the activity history, so nothing was "
                "changed. Try again, and tell an administrator if it keeps happening."
            )
        )
