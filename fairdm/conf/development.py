"""Development overrides for the production baseline.

Applied after the settings modules load when ``DJANGO_ENV=development``.
"""

import importlib.util

env = globals()["env"]
BASE_DIR = globals()["BASE_DIR"]

INSTALLED_APPS = globals().get("INSTALLED_APPS", [])
MIDDLEWARE = globals().get("MIDDLEWARE", [])

# Not a dependency of FairDM, so a portal has it only if it installs it.
if importlib.util.find_spec("django_browser_reload"):
    INSTALLED_APPS += [
        "django_browser_reload",
    ]

    MIDDLEWARE += [
        "django_browser_reload.middleware.BrowserReloadMiddleware",
    ]

# Development-only control-room panels. Dev-group dependencies, never production ones, so a
# portal has them only if it installs them. They go ahead of the dashboard that lists them.
for panel in ("dj_urls_panel", "dj_signals_panel"):
    if importlib.util.find_spec(panel):
        INSTALLED_APPS.insert(INSTALLED_APPS.index("dj_control_room"), panel)

DEBUG = True

# Surface thumbnail failures instead of degrading to a blank image.
THUMBNAIL_DEBUG = True

SECRET_KEY = env(
    "DJANGO_SECRET_KEY",
    default="django-insecure-dev-key-CHANGE-THIS-IN-PRODUCTION",
)

# A development server is reached by whatever name the machine has on the local network.
# Never in the production baseline, where an unset domain resolves to [].
ALLOWED_HOSTS = ["*"]

# `env()` defaults REDIS_URL to "", so test for a value. The baseline already reads the broker
# and the caches from it when it is set.
if not env("REDIS_URL"):
    import warnings

    warnings.warn(
        "REDIS_URL not set. Celery tasks will execute synchronously (CELERY_TASK_ALWAYS_EAGER=True) "
        "and every cache is held in process memory. Set REDIS_URL to test against Redis.",
        stacklevel=2,
    )
    CELERY_TASK_ALWAYS_EAGER = True

    # An unreachable Redis cache fails silently, and allauth's rate limiter reads that as
    # "limit reached": every sign-in returns 429.
    CACHES = {
        alias: {
            "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
            "LOCATION": alias,
        }
        for alias in globals()["CACHES"]
    }

EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

ACCOUNT_EMAIL_VERIFICATION = "none"
ACCOUNT_EMAIL_VERIFICATION_BY_CODE_ENABLED = False

CSRF_COOKIE_SECURE = False
SESSION_COOKIE_SECURE = False

# Browsers discard a `__Secure-` prefixed cookie sent without `Secure` (RFC 6265bis 4.1.3),
# so the baseline's prefix has to go with the flag or every POST fails CSRF.
CSRF_COOKIE_NAME = "csrftoken"
SESSION_COOKIE_NAME = "sessionid"

SECURE_SSL_REDIRECT = False
SECURE_HSTS_SECONDS = 0
SECURE_HSTS_INCLUDE_SUBDOMAINS = False
SECURE_HSTS_PRELOAD = False

# Media and backups stay on the local disk, whatever the S3_* variables say.
STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
    },
    "dbbackup": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
        "OPTIONS": {"location": env("BACKUP_DIR") or str(BASE_DIR / "backups")},
    },
}

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "verbose": {
            "format": "{levelname} {asctime} {module} {process:d} {thread:d} {message}",
            "style": "{",
        },
        "simple": {
            "format": "{levelname} {message}",
            "style": "{",
        },
    },
    "handlers": {
        "console": {
            "level": "DEBUG",
            "class": "logging.StreamHandler",
            "formatter": "verbose",
        },
    },
    "root": {
        "handlers": ["console"],
        "level": "INFO",
    },
    "loggers": {
        "django": {
            "handlers": ["console"],
            "level": "INFO",
            "propagate": False,
        },
        "django.db.backends": {
            "handlers": ["console"],
            "level": "WARNING",
            "propagate": False,
        },
        "fairdm": {
            "handlers": ["console"],
            "level": "DEBUG",
            "propagate": False,
        },
    },
}
