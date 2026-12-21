"""Tests for the createsuperuser command, which asks again for a blank email."""

from io import StringIO
from unittest import mock

import pytest
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError

PASSWORD = "a-long-unguessable-password"


class TTY(StringIO):
    """An input stream that reports itself as a terminal, as the prompts need."""

    def isatty(self):
        return True


def run_interactively(answers):
    """Run createsuperuser, answering its email prompts in turn; return its output."""
    stdout, stderr = StringIO(), StringIO()
    with (
        mock.patch("builtins.input", side_effect=answers),
        mock.patch("getpass.getpass", return_value=PASSWORD),
    ):
        call_command(
            "createsuperuser",
            interactive=True,
            stdin=TTY(),
            stdout=stdout,
            stderr=stderr,
        )
    return stdout.getvalue(), stderr.getvalue()


@pytest.mark.django_db
class TestABlankEmailIsAskedForAgain:
    def test_a_blank_answer_is_refused_and_the_next_one_is_used(self):
        _, errors = run_interactively(["", "admin@example.org"])

        assert "Email address cannot be blank." in errors
        admin = get_user_model().objects.get(is_superuser=True)
        assert admin.email == "admin@example.org"

    def test_without_prompts_a_blank_email_is_refused(self):
        with pytest.raises(CommandError, match="cannot be blank"):
            call_command(
                "createsuperuser", interactive=False, email="", stdout=StringIO()
            )

        assert not get_user_model().objects.filter(is_superuser=True).exists()
