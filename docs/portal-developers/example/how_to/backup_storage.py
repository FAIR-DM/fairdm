# Assigned in config/settings.py after `fairdm.setup()`, which defines STORAGES.
# ruff: noqa: F821

STORAGES["dbbackup"] = {
    "BACKEND": "django.core.files.storage.FileSystemStorage",
    "OPTIONS": {"location": "/mnt/backups"},
}
