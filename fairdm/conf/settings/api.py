"""REST API settings: Django REST Framework, drf-spectacular and CORS.

Owns the Django REST Framework, drf-spectacular (OpenAPI schema) and CORS
configuration, including the SPECTACULAR_SETTINGS title and description. A portal
overrides any of it by assignment after ``fairdm.setup()`` returns::

    REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]["user_day"] = "50000/day"
    REST_FRAMEWORK["PAGE_SIZE"] = 50
    FAIRDM_API_MAX_PAGE_SIZE = 500
    FAIRDM_API_ANON_MAX_PAGE_SIZE = 50
    SPECTACULAR_SETTINGS["TITLE"] = "My Portal API"
    SPECTACULAR_SETTINGS["DESCRIPTION"] = "A specialised API for my research domain."
    REST_KNOX["TOKEN_LIMIT_PER_USER"] = 5
    CORS_ALLOW_ALL_ORIGINS = False
    CORS_ALLOWED_ORIGINS = ["https://my-frontend.example.com"]

Overriding ``FAIRDM_API_TITLE``/``FAIRDM_API_DESCRIPTION`` after ``setup()``
has no effect on ``SPECTACULAR_SETTINGS`` — that dict is already built by the
time this layer's assignment runs. Override ``SPECTACULAR_SETTINGS`` itself.
"""

from django.core.exceptions import ImproperlyConfigured

from fairdm.api.settings import (
    CORS_ALLOW_ALL_ORIGINS,
    CORS_ALLOWED_ORIGINS,
    CORS_URLS_REGEX,
    FAIRDM_API_ANON_MAX_PAGE_SIZE,
    FAIRDM_API_DESCRIPTION,
    FAIRDM_API_MAX_PAGE_SIZE,
    FAIRDM_API_TITLE,
    REST_FRAMEWORK,
    REST_KNOX,
    SPECTACULAR_SETTINGS,
)

env = globals()["env"]

# No default: the right count depends on the deployment, and production refuses to start
# without one (fairdm.E601).
proxy_count = env("NUM_PROXIES", default="").strip()
if proxy_count:
    try:
        REST_FRAMEWORK = {**REST_FRAMEWORK, "NUM_PROXIES": int(proxy_count)}
    except ValueError:
        raise ImproperlyConfigured(
            f"NUM_PROXIES must be a whole number of proxies, not {proxy_count!r}."
        ) from None
del proxy_count

# Re-exported so `include()` picks them up in the caller's namespace.
__all__ = [
    "CORS_ALLOWED_ORIGINS",
    "CORS_ALLOW_ALL_ORIGINS",
    "CORS_URLS_REGEX",
    "FAIRDM_API_ANON_MAX_PAGE_SIZE",
    "FAIRDM_API_DESCRIPTION",
    "FAIRDM_API_MAX_PAGE_SIZE",
    "FAIRDM_API_TITLE",
    "REST_FRAMEWORK",
    "REST_KNOX",
    "SPECTACULAR_SETTINGS",
]
