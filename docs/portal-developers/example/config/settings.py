"""Settings for the sediment core portal."""

# `fairdm.setup()` defines BASE_DIR, MVP_CONFIG and every other setting it starts from.
# ruff: noqa: F821

import fairdm

fairdm.setup(apps=["sediments"])

CONTROLLED_VOCABULARIES = {
    "sediment-texture": {
        "source": BASE_DIR / "vocabularies" / "sediment-texture.ttl",
    },
}

PORTAL_DESCRIPTION = (
    "Sediment cores from lakes and coastal seas, sampled down to the centimetre."
)

HOME_PAGE_CONFIG = {
    "title": "Welcome to {site_name}",
    "lead": "Find a core, read what was measured on it and cite the data.",
}

MVP_CONFIG["theme"] = {
    "default": "corporate",
    "dark": "business",
}

LOGGING["loggers"]["sediments"] = {"handlers": ["console"], "level": "INFO"}

REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]["user_day"] = "50000/day"

FAIRDM_FACTORIES = {
    "sediments.SedimentSample": "sediments.factories.SedimentSampleFactory",
    "sediments.GrainSizeMeasurement": "sediments.factories.GrainSizeMeasurementFactory",
}
