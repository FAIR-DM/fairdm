"""The settings the loans addon adds to a portal that names it in ``fairdm.setup(addons=...)``."""

INSTALLED_APPS = [*INSTALLED_APPS, "loans"]  # noqa: F821 - in scope when FairDM runs this module
