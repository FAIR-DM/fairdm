"""The shared ``environ.Env`` reader and its declared variables."""

import logging

from environ import Env

#: Environments that ship a non-production override module. Every other name,
#: including typos and the empty string, composes the production baseline and is
#: checked as production.
NON_PRODUCTION_ENVIRONMENTS = frozenset({"development"})

#: The portal name an unset ``DJANGO_SITE_NAME`` gives. Production refuses it
#: (fairdm.E007).
PLACEHOLDER_SITE_NAME = "FairDM Demo"

env = Env(
    FAIRDM_INVITATION_ONLY_SIGNUP=(bool, False),
    FAIRDM_DISCOVER_SCHEMAS=(bool, True),
    DJANGO_ADMIN_URL=(str, "admin/"),
    # No default: the first administrator's address is given, never a development
    # account's.
    DJANGO_SUPERUSER_EMAIL=(str, ""),
    DJANGO_ALLOWED_HOSTS=(list, []),
    DJANGO_DEBUG=(bool, False),
    # No working default, so no key is published in FairDM's source (fairdm.E001).
    DJANGO_SECRET_KEY=(str, ""),
    # An unset domain stays empty so ALLOWED_HOSTS composes to [] rather than [""].
    DJANGO_SITE_DOMAIN=(str, ""),
    DJANGO_SITE_ID=(int, 1),
    DJANGO_SITE_NAME=(str, PLACEHOLDER_SITE_NAME),
    DJANGO_TIME_ZONE=(str, "UTC"),
    DJANGO_ROOT_URLCONF=(str, "config.urls"),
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
    # Replace the broker and result backend that are otherwise REDIS_URL on databases 1
    # and 2.
    CELERY_BROKER_URL=(str, ""),
    CELERY_RESULT_BACKEND=(str, ""),
    # Declared here so settings/logging.py needn't build its own Env.
    SENTRY_DSN=(str, ""),
    DJANGO_SENTRY_LOG_LEVEL=(int, logging.INFO),
    SENTRY_ENVIRONMENT=(str, "production"),
    SENTRY_TRACES_SAMPLE_RATE=(float, 0.0),
)
