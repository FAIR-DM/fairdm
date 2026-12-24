"""The test settings with the portal developer guides' example app installed."""

import sys
from pathlib import Path

EXAMPLE = Path(__file__).resolve().parents[2] / "docs" / "portal-developers" / "example"

# Appended, so the example's `config` package never shadows the repository's own.
sys.path.append(str(EXAMPLE))

from tests import settings as test_settings

globals().update(
    {name: value for name, value in vars(test_settings).items() if name.isupper()}
)

INSTALLED_APPS = [*test_settings.INSTALLED_APPS, "sediments"]

# The example's own vocabulary, read from its copy like FairDM's.
CONTROLLED_VOCABULARIES = {
    **test_settings.CONTROLLED_VOCABULARIES,
    "sediment-texture": {"source": EXAMPLE / "vocabularies" / "sediment-texture.ttl"},
}

# A database of its own, so the example's tests never share one with the suite that starts them.
DATABASES = {
    alias: {**database, "TEST": {"NAME": f"test_{database['NAME']}_docs_example"}}
    for alias, database in test_settings.DATABASES.items()
}
