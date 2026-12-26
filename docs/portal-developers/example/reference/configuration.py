"""A settings module that passes `fairdm.setup()` its directory and an environment file.

The configuration reference page includes it whole.
"""

from pathlib import Path

import fairdm

portal_dir = Path(__file__).resolve().parent.parent

fairdm.setup(
    apps=["sediments"],
    base_dir=portal_dir,
    env_file=str(portal_dir / ".env"),
)
