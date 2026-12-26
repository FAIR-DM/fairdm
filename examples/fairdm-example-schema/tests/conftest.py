import pytest
from django.core.management import call_command


@pytest.fixture(scope="session")
def django_db_setup(django_db_setup, django_db_blocker):
    """Load the vocabularies every sample refers to into the test database."""
    with django_db_blocker.unblock():
        call_command("sync_vocabularies", verbosity=0)
