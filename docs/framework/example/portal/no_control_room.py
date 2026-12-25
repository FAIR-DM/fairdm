# ruff: noqa: F821 - `fairdm.setup()` defines INSTALLED_APPS in the settings module
CONTROL_ROOM_APPS = {
    "dj_control_room_base",
    "dj_redis_panel",
    "dj_cache_panel",
    "dj_celery_panel",
    "dj_control_room",
    "dj_urls_panel",
    "dj_signals_panel",
}
INSTALLED_APPS = [app for app in INSTALLED_APPS if app not in CONTROL_ROOM_APPS]
