"""The settings the schema package adds to the portal that installs it."""

INSTALLED_APPS = [*INSTALLED_APPS, "fairdm_example_schema"]  # noqa: F821 - in scope when FairDM runs this module
