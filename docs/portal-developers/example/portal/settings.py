"""Settings for the sediment core portal."""

# `fairdm.setup()` defines BASE_DIR, the folder that holds this one.
# ruff: noqa: F821

import fairdm

fairdm.setup(apps=["sediments"])

CONTROLLED_VOCABULARIES = {
    "sediment-texture": {
        "source": BASE_DIR / "vocabularies" / "sediment-texture.ttl",
    },
}
