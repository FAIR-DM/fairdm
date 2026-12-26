"""The portal developer example's settings with the framework guides' loans addon installed."""

import sys
from pathlib import Path

from tests.test_docs import example_settings

EXAMPLE = Path(__file__).resolve().parents[2] / "docs" / "framework" / "example"

# After the repository's own modules, so nothing in it shadows them, and just before the
# sediments example, because both examples have a `reference` package and this suite
# includes the framework's.
sys.path.insert(sys.path.index(str(example_settings.EXAMPLE)), str(EXAMPLE))

globals().update(
    {name: value for name, value in vars(example_settings).items() if name.isupper()}
)

INSTALLED_APPS = [*example_settings.INSTALLED_APPS, "loans", "cores"]

# A database of its own, apart from the sediments example's and the suite's.
DATABASES = {
    alias: {
        **database,
        "TEST": {
            "NAME": database["TEST"]["NAME"].replace(
                "_docs_example", "_framework_example"
            )
        },
    }
    for alias, database in example_settings.DATABASES.items()
}
