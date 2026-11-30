"""Settings for the demo portal."""

import fairdm

fairdm.setup(
    apps=["demo"],
)

# Set `logo`, `title` or `lead` to False to hide it. `title` accepts a {site_name} placeholder.
HOME_PAGE_CONFIG = {
    "logo": True,
    "title": "Welcome to {site_name}",
    "lead": "Discover, explore and contribute to FAIR research data. This platform is FAIR by design, not as an afterthought.",
}

PORTAL_DESCRIPTION = "This research data portal provides a collaborative platform for sharing and discovering FAIR (Findable, Accessible, Interoperable, and Reusable) research data. Our community brings together researchers, organizations, and institutions to advance open science."


FAIRDM_FACTORIES = {}

# FairDM's vocabularies are loaded from the copies in the test fixtures, so neither the demo nor
# the test suite fetches anything over the network.
vocabulary_files = BASE_DIR / "tests" / "fixtures" / "vocabularies"  # noqa: F821

CONTROLLED_VOCABULARIES = {
    slug: {"source": vocabulary_files / f"{slug}.ttl"}
    for slug in (
        "contributor-roles",
        "date-types",
        "description-types",
        "identifier-types",
        "organization-types",
        "project-status",
        "relation-types",
        "sample-relation-types",
        "sample-status",
    )
}


# --- Signing-up prototype ------------------------------------------------------------------
# Joining is allauth's: its sign-up page, its email code, its social sign-in. These settings
# only turn on the parts the prototype uses.

# The email is confirmed with a code before the account can be used.
ACCOUNT_EMAIL_VERIFICATION = "mandatory"
ACCOUNT_EMAIL_VERIFICATION_BY_CODE_ENABLED = True

# The adapters decide where a new account goes next and which credited profile a sign-up becomes.
ACCOUNT_ADAPTER = "fairdm.contrib.onboarding.adapters.AccountAdapter"
SOCIALACCOUNT_ADAPTER = "fairdm.contrib.onboarding.adapters.SocialAccountAdapter"
ACCOUNT_FORMS = {**ACCOUNT_FORMS, "signup": "fairdm.contrib.onboarding.forms.SignupForm"}  # noqa: F821

# FAKED: no ORCID app credentials on the dev server, so allauth's test provider stands in for
# ORCID's sign-in. Remove it and set ORCID credentials to use the real provider.
INSTALLED_APPS = [*INSTALLED_APPS, "allauth.socialaccount.providers.dummy"]  # noqa: F821

# Emails go to the shared Mailpit inbox at http://devmail.jennings.top:8025
EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
EMAIL_HOST = "host.docker.internal"
EMAIL_PORT = 1025
EMAIL_USE_TLS = False
EMAIL_USE_SSL = False
EMAIL_HOST_USER = ""
EMAIL_HOST_PASSWORD = ""
DEFAULT_FROM_EMAIL = "FairDM Demo <no-reply@example.org>"
SERVER_EMAIL = DEFAULT_FROM_EMAIL
