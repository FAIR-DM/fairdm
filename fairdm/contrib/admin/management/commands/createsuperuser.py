"""Django's createsuperuser, asking again when the email prompt is left blank.

A person's email may be blank, because a profile created only to credit someone has none, so
the field's own validation accepts an empty answer and Django's command passes it on to the
manager, which refuses it with a traceback. An administrator signs in by email, so this
command treats a blank answer as invalid and asks again, as it does for any other.

It lives in the portal admin app because that app is installed ahead of
``django.contrib.auth``, and Django runs the first app's command of a given name.
"""

from django.contrib.auth.management.commands import createsuperuser
from django.utils.text import capfirst


class Command(createsuperuser.Command):
    """Create a superuser, refusing a blank email at the prompt."""

    def get_input_data(self, field, message, default=None):
        """Read one answer, refusing a blank one for the sign-in field.

        Args:
            field: The model field being asked for.
            message: The prompt.
            default: The value an empty answer stands for, if any.

        Returns:
            The cleaned answer, or ``None`` to ask again.
        """
        value = super().get_input_data(field, message, default)
        if field is self.username_field and value == "":
            self.stderr.write(
                f"Error: {capfirst(field.verbose_name)} cannot be blank."
            )
            return None
        return value
