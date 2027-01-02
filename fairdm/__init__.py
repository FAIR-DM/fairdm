"""FairDM, a framework for building FAIR research data portals."""

from importlib.metadata import PackageNotFoundError, version

from fairdm.conf.setup import setup
from fairdm.registry import config, register, registry

try:
    __version__ = version("fairdm")
except PackageNotFoundError:  # a checkout that was never installed
    __version__ = "0+unknown"

__all__ = [
    "config",
    "register",
    "registry",
    "setup",
]
