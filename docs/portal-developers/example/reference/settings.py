"""The settings changes the settings reference shows.

Each assignment changes a value `fairdm.setup()` built, as a portal's settings
module does after the call.
"""

# `fairdm.setup()` defines ALLOWED_HTML_TAGS, REST_FRAMEWORK and every other
# setting it starts from.
# ruff: noqa: F821

import fairdm

fairdm.setup(apps=["sediments"])

# Authentication and sign-in

ACCOUNT_EMAIL_CONFIRMATION_EXPIRE_DAYS = 7

# Profiles and claiming

CLAIM_TOKEN_MAX_AGE = 60 * 60 * 24 * 14  # fourteen days

# Records and content

# Let rendered markdown show images, from https addresses only.
ALLOWED_HTML_TAGS = [*ALLOWED_HTML_TAGS, "img"]
ALLOWED_HTML_ATTRIBUTES = {**ALLOWED_HTML_ATTRIBUTES, "img": ["src", "alt"]}

# REST API

REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]["user_day"] = "50000/day"

# Legal documents

MVP_COMPLIANCE_AGREEMENT_EXEMPT_URLS = [
    *MVP_COMPLIANCE_AGREEMENT_EXEMPT_URLS,
    "/status/",
]
