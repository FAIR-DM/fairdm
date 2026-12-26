"""The settings the schema package adds to the portal that installs it."""

# FairDM runs this module with the portal's settings already in scope.
INSTALLED_APPS = [*INSTALLED_APPS, "fairdm_example_schema"]  # noqa: F821
