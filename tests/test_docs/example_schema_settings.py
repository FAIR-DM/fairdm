"""The test settings with the installed schema packages discovered, as a portal has them."""

import os

os.environ["FAIRDM_DISCOVER_SCHEMAS"] = "true"

from tests import settings  # noqa: E402

globals().update(
    {name: value for name, value in vars(settings).items() if name.isupper()}
)

# A database of its own, apart from the suite's.
DATABASES = {
    alias: {
        **database,
        "TEST": {"NAME": f"test_{database['NAME']}_example_schema"},
    }
    for alias, database in settings.DATABASES.items()
}
