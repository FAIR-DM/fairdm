# ruff: noqa: F821 - `fairdm.setup()` defines SPECTACULAR_SETTINGS in the settings module
SPECTACULAR_SETTINGS["TITLE"] = "Sediment Cores Portal API"
SPECTACULAR_SETTINGS["DESCRIPTION"] = """\
## Sediment Cores Portal API

Programmatic access to the published sediment cores of this portal.

### Resources

- `/api/v1/datasets/` Datasets of cores
- `/api/v1/samples/sediment-samples/` Slices of a core
- `/api/v1/measurements/grain-size-measurements/` Grain size measurements
"""
SPECTACULAR_SETTINGS["VERSION"] = "2.0.0"
