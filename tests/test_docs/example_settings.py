"""The test settings with the portal developer guides' example app installed."""

import sys
from pathlib import Path

# Appended, so the example's `config` package never shadows the repository's own.
sys.path.append(
    str(Path(__file__).resolve().parents[2] / "docs" / "portal-developers" / "example"),
)

from tests import settings as test_settings

globals().update(
    {name: value for name, value in vars(test_settings).items() if name.isupper()}
)

INSTALLED_APPS = [*test_settings.INSTALLED_APPS, "sediments"]
