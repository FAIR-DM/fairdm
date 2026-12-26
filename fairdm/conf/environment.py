"""The shared ``environ.Env`` reader and its declared variables."""

import logging

from environ import Env

#: Environments that ship a non-production override module. Every other name,
#: including typos and the empty string, composes the production baseline and is
#: checked as production.
NON_PRODUCTION_ENVIRONMENTS = frozenset({"development"})

env = Env(
    FAIRDM_ALLOW_PUBLIC_REGISTRATION=(bool, True),
    FAIRDM_DISCOVER_SCHEMAS=(bool, True),
    DJANGO_ADMIN_URL=(str, "admin/"),
    # No default: the first administrator's address is given, never a development
    # account's.
    DJANGO_SUPERUSER_EMAIL=(str, ""),
    # No working default: an unset admin password resolves to an empty string. The
    # production-critical checks, not this read, refuse a boot.
    DJANGO_SUPERUSER_PASSWORD=(str, ""),
    DJANGO_ALLOWED_HOSTS=(list, []),
    DJANGO_CACHE=(bool, True),
    DJANGO_DEBUG=(bool, False),
    DJANGO_READ_DOT_ENV_FILE=(bool, False),
    # No working default, so no key is published in FairDM's source (fairdm.E001).
    DJANGO_SECRET_KEY=(str, ""),
    # An unset domain stays empty so ALLOWED_HOSTS composes to [] rather than [""].
    DJANGO_SITE_DOMAIN=(str, ""),
    DJANGO_SITE_ID=(int, 1),
    DJANGO_SITE_NAME=(str, "FairDM Demo"),
    DJANGO_TIME_ZONE=(str, "UTC"),
    DJANGO_ROOT_URLCONF=(str, "config.urls"),
    DJANGO_SECURE=(bool, True),
    DJANGO_SECURE_HSTS_SECONDS=(int, 60),
    DJANGO_SECURE_HSTS_PRELOAD=(bool, False),
    DATABASE_URL=(str, ""),
    POSTGRES_DB=(str, ""),
    POSTGRES_PASSWORD=(str, ""),
    POSTGRES_USER=(str, "postgres"),
    POSTGRES_HOST=(str, "postgres"),
    POSTGRES_PORT=(int, 5432),
    # Only where GDAL or GEOS is not on the system library path, as on some macOS and Windows setups.
    GDAL_LIBRARY_PATH=(str, ""),
    GEOS_LIBRARY_PATH=(str, ""),
    EMAIL_HOST=(str, ""),
    EMAIL_HOST_USER=(str, ""),
    EMAIL_HOST_PASSWORD=(str, ""),
    EMAIL_PORT=(int, 587),
    EMAIL_USE_TLS=(bool, True),
    EMAIL_BACKEND=(str, "django.core.mail.backends.smtp.EmailBackend"),
    S3_REGION_NAME=(str, ""),
    S3_BUCKET_NAME=(str, ""),
    S3_ACCESS_KEY_ID=(str, ""),
    S3_SECRET_ACCESS_KEY=(str, ""),
    # The address of an S3-compatible provider other than AWS. Empty uses AWS.
    S3_ENDPOINT_URL=(str, ""),
    # Where development writes its backups. Empty keeps them beside the project.
    BACKUP_DIR=(str, ""),
    # The bucket production backups go to. Empty uses the media bucket.
    BACKUP_S3_BUCKET_NAME=(str, ""),
    BACKUP_KEEP=(int, 4),
    # The armoured public key backups are encrypted to. Production requires it.
    BACKUP_PUBLIC_KEY=(str, ""),
    BACKUP_SERVER_NAME=(str, "fairdm"),
    REDIS_URL=(str, ""),
    USE_DOCKER=(bool, False),
    # Declared here so settings/logging.py needn't build its own Env.
    SENTRY_DSN=(str, ""),
    DJANGO_SENTRY_LOG_LEVEL=(int, logging.INFO),
    SENTRY_ENVIRONMENT=(str, "production"),
    SENTRY_TRACES_SAMPLE_RATE=(float, 0.0),
)
