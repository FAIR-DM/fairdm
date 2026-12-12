"""The shipped formats register before any format a portal adds."""

import runpy
from pathlib import Path

import fairdm

SETTINGS = Path(fairdm.__file__).parent / "conf/settings/apps.py"
PORTAL = "myportal.apps.MyPortalConfig"


class TestAppOrder:
    def test_the_shipped_formats_come_ahead_of_a_portals_apps(self, tmp_path):
        settings = runpy.run_path(
            str(SETTINGS),
            init_globals={"BASE_DIR": Path(tmp_path), "FAIRDM_APPS": [PORTAL]},
        )
        installed = settings["INSTALLED_APPS"]

        assert installed.index("fairdm.contrib.formats") < installed.index(PORTAL)
