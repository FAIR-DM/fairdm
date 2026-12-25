# ruff: noqa: F821 - `fairdm.setup()` defines CACHES in the settings module
DJ_REDIS_PANEL_SETTINGS = {
    "REQUIRE_SUPERUSER": True,
    "INSTANCES": {
        "default": {
            "url": CACHES["default"]["LOCATION"],
            "features": {
                "ALLOW_KEY_EDIT": True,
                "ALLOW_KEY_DELETE": False,
                "ALLOW_TTL_UPDATE": False,
            },
        }
    },
}
