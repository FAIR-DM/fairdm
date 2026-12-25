# ruff: noqa: F821 - `fairdm.setup()` defines REST_FRAMEWORK in the settings module
REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]["user_day"] = "100000/day"
REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]["anon_burst"] = "60/minute"
